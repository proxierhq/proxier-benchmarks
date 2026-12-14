package snapshot

import (
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"os"
	"path"
	"path/filepath"
	"strconv"
	"strings"
	"time"
)

const (
	// OpenScrapingReadmeFile is the repository-relative path to the root README.
	OpenScrapingReadmeFile = "README.md"

	// OpenScrapingResultsStartMarker and OpenScrapingResultsEndMarker bound the
	// section of the root README updated by the Open Scraping daily snapshot bot.
	OpenScrapingResultsStartMarker = "<!-- open-scraping:results:start -->"
	OpenScrapingResultsEndMarker   = "<!-- open-scraping:results:end -->"

	// OpenScrapingLeaderboardURL is the live Open Scraping leaderboard page.
	OpenScrapingLeaderboardURL = "https://proxier.com/benchmarks/open-scraping"

	// OpenScrapingControlSlug identifies the unpatched stock Chrome control contender.
	OpenScrapingControlSlug = "chrome-cdp"

	// OpenScrapingControlLabel is the Tool column label for the stock Chrome control.
	OpenScrapingControlLabel = "Chrome (control)"

	openScrapingSeedsContendersPath = "benchmarks/open-scraping/seeds/contenders.json"
	openScrapingSeedsTargetsPath    = "benchmarks/open-scraping/seeds/targets.json"
)

// IsCompleteOpenScrapingSnapshot reports whether snap represents a complete
// Open Scraping daily run suitable for updating the root README results table.
//
// A complete snapshot must have a non-zero completion timestamp, a valid date,
// at least one contender including the stock Chrome control, identical positive
// attempt counts across all contenders with matching verdict totals, and an
// Attempts matrix covering every contender across the exact same set of domains.
func IsCompleteOpenScrapingSnapshot(snap DailySnapshot) bool {
	if snap.CompletedAt.IsZero() {
		return false
	}

	if trimmedDate := strings.TrimSpace(snap.Date); trimmedDate != "" {
		t, err := time.Parse(dateLayout, trimmedDate)
		if err != nil || t.Format(dateLayout) != trimmedDate {
			return false
		}
	}

	if len(snap.Contenders) == 0 {
		return false
	}

	type verdictCounts struct {
		pass    int
		blocked int
		errCnt  int
	}

	expected := make(map[string]verdictCounts, len(snap.Contenders))
	siteCount := 0
	hasControl := false

	for i, c := range snap.Contenders {
		slug := strings.TrimSpace(c.ContenderSlug)
		if slug == "" {
			return false
		}
		if _, dup := expected[slug]; dup {
			return false
		}
		if slug == OpenScrapingControlSlug {
			hasControl = true
		}
		if c.TotalAttempts <= 0 || c.PassCount < 0 || c.BlockedCount < 0 || c.ErrorCount < 0 {
			return false
		}
		if c.PassCount+c.BlockedCount+c.ErrorCount != c.TotalAttempts {
			return false
		}
		if i == 0 {
			siteCount = c.TotalAttempts
		} else if c.TotalAttempts != siteCount {
			return false
		}
		expected[slug] = verdictCounts{
			pass:    c.PassCount,
			blocked: c.BlockedCount,
			errCnt:  c.ErrorCount,
		}
	}

	if !hasControl || siteCount <= 0 {
		return false
	}

	if len(snap.Attempts) != len(snap.Contenders)*siteCount {
		return false
	}

	type attemptPair struct {
		slug   string
		domain string
	}

	seenPairs := make(map[attemptPair]struct{}, len(snap.Attempts))
	domains := make(map[string]struct{}, siteCount)
	observed := make(map[string]verdictCounts, len(snap.Contenders))

	for _, a := range snap.Attempts {
		slug := strings.TrimSpace(a.ContenderSlug)
		domain := strings.TrimSpace(a.Domain)
		if slug == "" || domain == "" {
			return false
		}
		if _, known := expected[slug]; !known {
			return false
		}
		pair := attemptPair{slug: slug, domain: domain}
		if _, dup := seenPairs[pair]; dup {
			return false
		}
		seenPairs[pair] = struct{}{}
		domains[domain] = struct{}{}

		counts := observed[slug]
		switch a.Verdict {
		case "pass":
			counts.pass++
		case "blocked":
			counts.blocked++
		default:
			counts.errCnt++
		}
		observed[slug] = counts
	}

	if len(domains) != siteCount {
		return false
	}

	for slug, want := range expected {
		if observed[slug] != want {
			return false
		}
	}

	if len(snap.ExpectedContenders) > 0 {
		wantContenders := make(map[string]struct{}, len(snap.ExpectedContenders))
		for _, rawSlug := range snap.ExpectedContenders {
			slug := strings.TrimSpace(rawSlug)
			if slug == "" {
				return false
			}
			wantContenders[slug] = struct{}{}
		}
		if len(wantContenders) == 0 {
			return false
		}
		for slug := range wantContenders {
			if _, ok := expected[slug]; !ok {
				return false
			}
		}
	}

	if len(snap.ExpectedDomains) > 0 {
		wantDomains := make(map[string]struct{}, len(snap.ExpectedDomains))
		for _, rawDomain := range snap.ExpectedDomains {
			domain := strings.TrimSpace(rawDomain)
			if domain == "" {
				return false
			}
			wantDomains[domain] = struct{}{}
		}
		if len(wantDomains) == 0 {
			return false
		}
		for domain := range wantDomains {
			if _, ok := domains[domain]; !ok {
				return false
			}
		}
	}

	return true
}

// RenderOpenScrapingResultsMarkdown renders the neutral Markdown summary block
// placed between OpenScrapingResultsStartMarker and OpenScrapingResultsEndMarker.
func RenderOpenScrapingResultsMarkdown(snap DailySnapshot, snapshotRelPath string) (string, error) {
	if !IsCompleteOpenScrapingSnapshot(snap) {
		return "", errors.New("snapshot: cannot render README results from an incomplete Open Scraping snapshot")
	}

	norm := snap.Normalize()
	if strings.TrimSpace(norm.Date) == "" {
		norm.Date = norm.CompletedAt.UTC().Format(dateLayout)
	}

	siteCount := norm.Contenders[0].TotalAttempts
	siteLabel := "sites"
	if siteCount == 1 {
		siteLabel = "site"
	}

	methodVer := strings.TrimPrefix(strings.TrimSpace(norm.MethodologyVersion), "v")
	if methodVer == "" {
		methodVer = MethodologyVersion
	}

	relLink, err := formatOpenScrapingSnapshotLink(snapshotRelPath, norm.Date)
	if err != nil {
		return "", err
	}

	var b strings.Builder
	fmt.Fprintf(&b, "Run of %s · methodology v%s · %d %s\n\n", norm.Date, methodVer, siteCount, siteLabel)
	b.WriteString("| Rank | Tool | Success | Median time (s) | Median memory (MB) |\n")
	b.WriteString("| ---: | :--- | ---: | ---: | ---: |\n")

	for i, c := range norm.Contenders {
		toolName := formatOpenScrapingToolName(c)
		successPct := (float64(c.PassCount) / float64(c.TotalAttempts)) * 100.0
		successCell := fmt.Sprintf("%.1f%% (%d/%d)", successPct, c.PassCount, c.TotalAttempts)
		timeCell := formatMedianSeconds(c.LatencyP50MS)
		memCell := formatMedianMemoryMB(c.MemoryP50MB)
		fmt.Fprintf(&b, "| %d | %s | %s | %s | %s |\n", i+1, toolName, successCell, timeCell, memCell)
	}

	fmt.Fprintf(&b, "\n[Leaderboard](%s) · [Raw JSON (%s)](%s)", OpenScrapingLeaderboardURL, norm.Date, relLink)
	return b.String(), nil
}

// UpdateOpenScrapingReadme rewrites only the text between
// OpenScrapingResultsStartMarker and OpenScrapingResultsEndMarker in readmePath.
//
// If snap is incomplete, readmePath is left untouched and (false, nil) is returned.
// Returns (true, nil) when the file contents changed and were atomically written.
func UpdateOpenScrapingReadme(readmePath string, snap DailySnapshot, snapshotRelPath string) (bool, error) {
	if !IsCompleteOpenScrapingSnapshot(snap) {
		return false, nil
	}

	rendered, err := RenderOpenScrapingResultsMarkdown(snap, snapshotRelPath)
	if err != nil {
		return false, err
	}

	raw, err := os.ReadFile(readmePath)
	if err != nil {
		return false, fmt.Errorf("snapshot: read README %q: %w", readmePath, err)
	}

	original := string(raw)
	updated, err := replaceMarkedBlock(original, OpenScrapingResultsStartMarker, OpenScrapingResultsEndMarker, rendered)
	if err != nil {
		return false, fmt.Errorf("snapshot: update README %q: %w", readmePath, err)
	}
	if updated == original {
		return false, nil
	}

	if err := writeFileAtomic(filepath.Dir(readmePath), readmePath, []byte(updated)); err != nil {
		return false, err
	}
	return true, nil
}

func replaceMarkedBlock(doc, startMarker, endMarker, body string) (string, error) {
	startCount := strings.Count(doc, startMarker)
	endCount := strings.Count(doc, endMarker)
	if startCount != 1 || endCount != 1 {
		return "", fmt.Errorf("expected exactly one %s and one %s marker (found %d start, %d end)", startMarker, endMarker, startCount, endCount)
	}

	startIdx := strings.Index(doc, startMarker)
	endIdx := strings.Index(doc, endMarker)
	afterStart := startIdx + len(startMarker)
	if endIdx < afterStart {
		return "", fmt.Errorf("end marker %s appears before start marker %s", endMarker, startMarker)
	}

	return doc[:afterStart] + "\n" + body + "\n" + doc[endIdx:], nil
}

func formatOpenScrapingToolName(c ContenderSummary) string {
	if strings.TrimSpace(c.ContenderSlug) == OpenScrapingControlSlug {
		return OpenScrapingControlLabel
	}
	name := strings.TrimSpace(c.DisplayName)
	if name == "" {
		name = strings.TrimSpace(c.ContenderSlug)
	}
	name = strings.ReplaceAll(name, "\r", " ")
	name = strings.ReplaceAll(name, "\n", " ")
	name = strings.ReplaceAll(name, "|", `\|`)
	return name
}

func formatMedianSeconds(ms *float64) string {
	if ms == nil || math.IsNaN(*ms) || math.IsInf(*ms, 0) || *ms < 0 {
		return "—"
	}
	secs := *ms / 1000.0
	if secs == 0 {
		secs = 0 // avoid "-0.0"
	}
	return fmt.Sprintf("%.1f", secs)
}

func formatMedianMemoryMB(mb *float64) string {
	if mb == nil || math.IsNaN(*mb) || math.IsInf(*mb, 0) || *mb < 0 {
		return "—"
	}
	return formatIntWithCommas(int64(math.Round(*mb)))
}

func formatIntWithCommas(n int64) string {
	neg := n < 0
	if neg {
		n = -n
	}
	s := strconv.FormatInt(n, 10)
	if len(s) <= 3 {
		if neg {
			return "-" + s
		}
		return s
	}

	var b strings.Builder
	if neg {
		b.WriteByte('-')
	}
	rem := len(s) % 3
	if rem > 0 {
		b.WriteString(s[:rem])
		if len(s) > rem {
			b.WriteByte(',')
		}
	}
	for i := rem; i < len(s); i += 3 {
		if i > rem {
			b.WriteByte(',')
		}
		b.WriteString(s[i : i+3])
	}
	return b.String()
}

func formatOpenScrapingSnapshotLink(snapshotRelPath, dateStr string) (string, error) {
	cleaned := strings.TrimSpace(snapshotRelPath)
	if cleaned == "" {
		cleaned = path.Join(DefaultSubdir, dateStr+".json")
	} else {
		cleaned = path.Clean(filepath.ToSlash(cleaned))
	}
	if cleaned == "." || cleaned == "/" || strings.HasPrefix(cleaned, "/") || strings.HasPrefix(cleaned, "..") {
		return "", fmt.Errorf("snapshot: invalid relative snapshot path %q", snapshotRelPath)
	}
	return "./" + strings.TrimPrefix(cleaned, "./"), nil
}

func loadOpenScrapingSeedExpectations(repoDir string) ([]string, []string, error) {
	var contenders []string
	contendersPath := filepath.Join(repoDir, filepath.FromSlash(openScrapingSeedsContendersPath))
	if raw, err := os.ReadFile(contendersPath); err == nil {
		var rows []struct {
			Slug    string `json:"slug"`
			Enabled *bool  `json:"enabled"`
		}
		if err := json.Unmarshal(raw, &rows); err != nil {
			return nil, nil, fmt.Errorf("snapshot: parse seed contenders %q: %w", contendersPath, err)
		}
		for _, row := range rows {
			if row.Enabled != nil && !*row.Enabled {
				continue
			}
			if slug := strings.TrimSpace(row.Slug); slug != "" {
				contenders = append(contenders, slug)
			}
		}
	} else if !errors.Is(err, os.ErrNotExist) {
		return nil, nil, fmt.Errorf("snapshot: read seed contenders %q: %w", contendersPath, err)
	}

	var domains []string
	targetsPath := filepath.Join(repoDir, filepath.FromSlash(openScrapingSeedsTargetsPath))
	if raw, err := os.ReadFile(targetsPath); err == nil {
		var rows []struct {
			Domain  string `json:"domain"`
			Enabled *bool  `json:"enabled"`
		}
		if err := json.Unmarshal(raw, &rows); err != nil {
			return nil, nil, fmt.Errorf("snapshot: parse seed targets %q: %w", targetsPath, err)
		}
		for _, row := range rows {
			if row.Enabled != nil && !*row.Enabled {
				continue
			}
			if domain := strings.TrimSpace(row.Domain); domain != "" {
				domains = append(domains, domain)
			}
		}
	} else if !errors.Is(err, os.ErrNotExist) {
		return nil, nil, fmt.Errorf("snapshot: read seed targets %q: %w", targetsPath, err)
	}

	return contenders, domains, nil
}

func readmeReferencesSnapshot(readmePath, snapshotRelPath, dateStr string) (bool, error) {
	raw, err := os.ReadFile(readmePath)
	if err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return false, nil
		}
		return false, fmt.Errorf("snapshot: read README %q: %w", readmePath, err)
	}
	relLink, err := formatOpenScrapingSnapshotLink(snapshotRelPath, dateStr)
	if err != nil {
		return false, err
	}
	doc := string(raw)
	bareRel := strings.TrimPrefix(relLink, "./")
	return strings.Contains(doc, "("+relLink+")") || strings.Contains(doc, "("+bareRel+")"), nil
}

func existingSnapshotIsComplete(snapshotPath string) (bool, error) {
	raw, err := os.ReadFile(snapshotPath)
	if err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return false, nil
		}
		return false, fmt.Errorf("snapshot: read existing snapshot %q: %w", snapshotPath, err)
	}
	var existing DailySnapshot
	if err := json.Unmarshal(raw, &existing); err != nil {
		return false, nil
	}
	// Evaluate the stored snapshot's own structural completeness without imposing
	// a later run's expanded catalog, so an incomplete retry cannot overwrite a
	// previously complete historical snapshot after a new tool or site is enabled.
	return IsCompleteOpenScrapingSnapshot(existing), nil
}
