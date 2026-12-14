package snapshot

import (
	"context"
	"encoding/json"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/proxierhq/proxier-benchmarks/benchmarks/open-scraping/internal/metrics"
)

func floatPtr(v float64) *float64 { return &v }

func makeCompleteSampleSnapshot(t *testing.T, dateStr string) DailySnapshot {
	t.Helper()

	completedAt, err := time.Parse(time.RFC3339, dateStr+"T03:05:00Z")
	if err != nil {
		t.Fatalf("parse sample date %q: %v", dateStr, err)
	}

	domains := []string{"site-a.example", "site-b.example", "site-c.example", "site-d.example"}
	type toolSpec struct {
		slug        string
		displayName string
		kind        string
		pass        int
		blocked     int
		errCnt      int
		latP50      *float64
		memP50      *float64
	}

	// Intentionally out of ranking order so the test proves sorting uses metrics.CompareRollups.
	specs := []toolSpec{
		{
			slug:        "zero-pass-tool",
			displayName: "ZeroPass",
			kind:        "http",
			pass:        0,
			blocked:     3,
			errCnt:      1,
			latP50:      nil,
			memP50:      nil,
		},
		{
			slug:        "chrome-cdp",
			displayName: "Chrome (Plain CDP Baseline)",
			kind:        "browser",
			pass:        3,
			blocked:     1,
			errCnt:      0,
			latP50:      floatPtr(13626.5),
			memP50:      floatPtr(607.87),
		},
		{
			slug:        "invisible-playwright",
			displayName: "Invisible Playwright",
			kind:        "browser",
			pass:        4,
			blocked:     0,
			errCnt:      0,
			latP50:      floatPtr(17192.5),
			memP50:      floatPtr(1044.89),
		},
		{
			slug:        "wreq",
			displayName: "wreq",
			kind:        "http",
			pass:        3,
			blocked:     1,
			errCnt:      0,
			latP50:      floatPtr(1833.5),
			memP50:      floatPtr(18.68),
		},
	}

	contenders := make([]ContenderSummary, 0, len(specs))
	attempts := make([]AttemptRecord, 0, len(specs)*len(domains))

	for _, sp := range specs {
		total := sp.pass + sp.blocked + sp.errCnt
		contenders = append(contenders, ContenderSummary{
			ContenderRollup: metrics.ContenderRollup{
				ContenderSlug: sp.slug,
				TotalAttempts: total,
				PassCount:     sp.pass,
				BlockedCount:  sp.blocked,
				ErrorCount:    sp.errCnt,
				SuccessRate:   (float64(sp.pass) / float64(total)) * 100.0,
				LatencyP50MS:  sp.latP50,
				LatencyP95MS:  sp.latP50,
				MemoryP50MB:   sp.memP50,
				MemoryP95MB:   sp.memP50,
			},
			DisplayName: sp.displayName,
			Kind:        sp.kind,
		})

		idx := 0
		for i := 0; i < sp.pass; i++ {
			attempts = append(attempts, AttemptRecord{
				ContenderSlug: sp.slug,
				Domain:        domains[idx],
				Verdict:       "pass",
				VerdictSource: "tier2_jev",
				TimingMS:      1000,
				MemoryScope:   "container_cgroup",
			})
			idx++
		}
		for i := 0; i < sp.blocked; i++ {
			attempts = append(attempts, AttemptRecord{
				ContenderSlug: sp.slug,
				Domain:        domains[idx],
				Verdict:       "blocked",
				VerdictSource: "tier1",
				TimingMS:      500,
				MemoryScope:   "container_cgroup",
			})
			idx++
		}
		for i := 0; i < sp.errCnt; i++ {
			attempts = append(attempts, AttemptRecord{
				ContenderSlug: sp.slug,
				Domain:        domains[idx],
				Verdict:       "error",
				VerdictSource: "tier1",
				TimingMS:      500,
				MemoryScope:   "container_cgroup",
			})
			idx++
		}
	}

	return DailySnapshot{
		SchemaVersion:      SchemaVersion,
		MethodologyVersion: "1.1",
		RunID:              "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
		Date:               dateStr,
		RunnerLocation:     "UK (London)",
		JudgeMode:          "jev",
		CompletedAt:        completedAt,
		Contenders:         contenders,
		Attempts:           attempts,
	}
}

func TestRenderOpenScrapingResultsMarkdown(t *testing.T) {
	snap := makeCompleteSampleSnapshot(t, "2026-12-14")

	got, err := RenderOpenScrapingResultsMarkdown(snap, "benchmarks/open-scraping/results/daily/2026-12-14.json")
	if err != nil {
		t.Fatalf("RenderOpenScrapingResultsMarkdown error: %v", err)
	}

	want := strings.Join([]string{
		"Run of 2026-12-14 · methodology v1.1 · 4 sites",
		"",
		"| Rank | Tool | Success | Median time (s) | Median memory (MB) |",
		"| ---: | :--- | ---: | ---: | ---: |",
		"| 1 | Invisible Playwright | 100.0% (4/4) | 17.2 | 1,045 |",
		"| 2 | wreq | 75.0% (3/4) | 1.8 | 19 |",
		"| 3 | Chrome (control) | 75.0% (3/4) | 13.6 | 608 |",
		"| 4 | ZeroPass | 0.0% (0/4) | — | — |",
		"",
		"[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-14)](./benchmarks/open-scraping/results/daily/2026-12-14.json)",
	}, "\n")

	if got != want {
		t.Fatalf("rendered markdown mismatch:\n--- got ---\n%s\n--- want ---\n%s", got, want)
	}

	lower := strings.ToLower(got)
	for _, forbidden := range []string{"best", "winner", "🥇", "🥈", "🥉", "🏆"} {
		if strings.Contains(lower, forbidden) {
			t.Errorf("rendered markdown contains non-neutral token %q", forbidden)
		}
	}
}

func TestRenderOpenScrapingResultsMarkdownAll20ToolsFixture(t *testing.T) {
	raw, err := os.ReadFile(filepath.Join("testdata", "open_scraping_20_tools.json"))
	if err != nil {
		t.Fatalf("read testdata fixture: %v", err)
	}
	var snap DailySnapshot
	if err := json.Unmarshal(raw, &snap); err != nil {
		t.Fatalf("unmarshal fixture: %v", err)
	}
	if len(snap.Contenders) != 20 {
		t.Fatalf("fixture contenders = %d, want 20", len(snap.Contenders))
	}
	if !IsCompleteOpenScrapingSnapshot(snap) {
		t.Fatal("expected 20-tool fixture to be treated as complete")
	}

	got, err := RenderOpenScrapingResultsMarkdown(snap, "benchmarks/open-scraping/results/daily/2026-12-14.json")
	if err != nil {
		t.Fatalf("RenderOpenScrapingResultsMarkdown: %v", err)
	}

	if !strings.HasPrefix(got, "Run of 2026-12-14 · methodology v1.1 · 4 sites\n\n") {
		t.Errorf("unexpected header line:\n%s", got)
	}
	if !strings.Contains(got, "| Chrome (control) |") {
		t.Errorf("missing Chrome (control) row:\n%s", got)
	}
	if strings.Contains(got, "Chrome (Plain CDP Baseline)") {
		t.Errorf("control row should use Chrome (control) label:\n%s", got)
	}
	if !strings.Contains(got, "| 1 | curl_cffi | 100.0% (4/4) | 1.8 | 25 |") {
		t.Errorf("missing rank 1 row:\n%s", got)
	}
	if !strings.Contains(got, "| 20 | Zendriver | 0.0% (0/4) | — | — |") {
		t.Errorf("missing 20th contender row with nil latency/memory:\n%s", got)
	}
	if !strings.HasSuffix(got, "[Leaderboard](https://proxier.com/benchmarks/open-scraping) · [Raw JSON (2026-12-14)](./benchmarks/open-scraping/results/daily/2026-12-14.json)") {
		t.Errorf("unexpected footer links:\n%s", got)
	}
}

func TestUpdateOpenScrapingReadmePreservesOutsideText(t *testing.T) {
	dir := t.TempDir()
	readmePath := filepath.Join(dir, "README.md")

	prefix := "# Proxier Benchmarks\n\nIntro with special chars: & <> \"quotes\" `code`.\n\n## Open Scraping — Latest Results\n\n"
	suffix := "\n\n## Repository Structure\n\n- Keep every byte untouched (including trailing spaces).  \n"
	initial := prefix + OpenScrapingResultsStartMarker + "\nstale placeholder content\n" + OpenScrapingResultsEndMarker + suffix

	if err := os.WriteFile(readmePath, []byte(initial), 0o644); err != nil {
		t.Fatalf("seed README: %v", err)
	}

	snap := makeCompleteSampleSnapshot(t, "2026-12-14")
	relPath := "benchmarks/open-scraping/results/daily/2026-12-14.json"

	updated, err := UpdateOpenScrapingReadme(readmePath, snap, relPath)
	if err != nil {
		t.Fatalf("UpdateOpenScrapingReadme error: %v", err)
	}
	if !updated {
		t.Fatal("expected README to be reported as updated")
	}

	gotBytes, err := os.ReadFile(readmePath)
	if err != nil {
		t.Fatalf("read updated README: %v", err)
	}
	got := string(gotBytes)

	if !strings.HasPrefix(got, prefix+OpenScrapingResultsStartMarker+"\n") {
		t.Fatalf("text before start marker was modified:\n%s", got)
	}
	if !strings.HasSuffix(got, "\n"+OpenScrapingResultsEndMarker+suffix) {
		t.Fatalf("text after end marker was modified:\n%s", got)
	}
	if strings.Contains(got, "stale placeholder content") {
		t.Fatal("old content between markers was not replaced")
	}

	// Second call with the same snapshot must be a no-op.
	updatedAgain, err := UpdateOpenScrapingReadme(readmePath, snap, relPath)
	if err != nil {
		t.Fatalf("second UpdateOpenScrapingReadme error: %v", err)
	}
	if updatedAgain {
		t.Fatal("expected second identical update to report updated=false")
	}
}

func TestUpdateOpenScrapingReadmeLeavesIncompleteRunUnchanged(t *testing.T) {
	base := makeCompleteSampleSnapshot(t, "2026-12-14")

	cases := []struct {
		name   string
		mutate func(s *DailySnapshot)
	}{
		{
			name: "zero completed_at",
			mutate: func(s *DailySnapshot) {
				s.CompletedAt = time.Time{}
			},
		},
		{
			name: "no contenders",
			mutate: func(s *DailySnapshot) {
				s.Contenders = nil
				s.Attempts = nil
			},
		},
		{
			name: "missing control contender",
			mutate: func(s *DailySnapshot) {
				var contenders []ContenderSummary
				for _, c := range s.Contenders {
					if c.ContenderSlug != OpenScrapingControlSlug {
						contenders = append(contenders, c)
					}
				}
				var attempts []AttemptRecord
				for _, a := range s.Attempts {
					if a.ContenderSlug != OpenScrapingControlSlug {
						attempts = append(attempts, a)
					}
				}
				s.Contenders = contenders
				s.Attempts = attempts
			},
		},
		{
			name: "mismatched contender total_attempts",
			mutate: func(s *DailySnapshot) {
				s.Contenders[0].TotalAttempts--
				s.Contenders[0].BlockedCount--
				s.Attempts = s.Attempts[:len(s.Attempts)-1]
			},
		},
		{
			name: "truncated attempts list",
			mutate: func(s *DailySnapshot) {
				s.Attempts = s.Attempts[:len(s.Attempts)-1]
			},
		},
		{
			name: "verdict counts do not sum to total_attempts",
			mutate: func(s *DailySnapshot) {
				s.Contenders[1].PassCount--
			},
		},
		{
			name: "duplicate domain hiding missing site",
			mutate: func(s *DailySnapshot) {
				s.Attempts[len(s.Attempts)-1].Domain = s.Attempts[len(s.Attempts)-2].Domain
			},
		},
		{
			name: "missing an expected contender from roster",
			mutate: func(s *DailySnapshot) {
				s.ExpectedContenders = []string{"invisible-playwright", "wreq", "chrome-cdp", "zero-pass-tool", "missing-tool"}
			},
		},
		{
			name: "missing an expected domain from site set",
			mutate: func(s *DailySnapshot) {
				s.ExpectedDomains = []string{"site-a.example", "site-b.example", "site-c.example", "site-d.example", "site-e.example"}
			},
		},
	}

	const sentinel = "# Header\n\n" + OpenScrapingResultsStartMarker + "\nDO NOT TOUCH\n" + OpenScrapingResultsEndMarker + "\n\n# Footer\n"

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			snap := base.Normalize()
			tc.mutate(&snap)

			if IsCompleteOpenScrapingSnapshot(snap) {
				t.Fatalf("expected IsCompleteOpenScrapingSnapshot to return false for %s", tc.name)
			}

			readmePath := filepath.Join(t.TempDir(), "README.md")
			if err := os.WriteFile(readmePath, []byte(sentinel), 0o644); err != nil {
				t.Fatalf("seed README: %v", err)
			}

			updated, err := UpdateOpenScrapingReadme(readmePath, snap, "benchmarks/open-scraping/results/daily/2026-12-14.json")
			if err != nil {
				t.Fatalf("UpdateOpenScrapingReadme unexpected error: %v", err)
			}
			if updated {
				t.Fatalf("expected updated=false for incomplete snapshot (%s)", tc.name)
			}

			got, err := os.ReadFile(readmePath)
			if err != nil {
				t.Fatalf("read README: %v", err)
			}
			if string(got) != sentinel {
				t.Fatalf("README was modified for incomplete snapshot (%s):\ngot:\n%s\nwant:\n%s", tc.name, string(got), sentinel)
			}
		})
	}
}

func TestUpdateOpenScrapingReadmeFailsClosedOnBrokenMarkers(t *testing.T) {
	snap := makeCompleteSampleSnapshot(t, "2026-12-14")

	for _, tc := range []struct {
		name string
		body string
	}{
		{name: "missing markers", body: "# Just a README\n"},
		{name: "missing end marker", body: OpenScrapingResultsStartMarker + "\nhello\n"},
		{name: "reversed markers", body: OpenScrapingResultsEndMarker + "\n" + OpenScrapingResultsStartMarker + "\n"},
		{name: "duplicate start marker", body: OpenScrapingResultsStartMarker + "\n" + OpenScrapingResultsStartMarker + "\n" + OpenScrapingResultsEndMarker + "\n"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			readmePath := filepath.Join(t.TempDir(), "README.md")
			if err := os.WriteFile(readmePath, []byte(tc.body), 0o644); err != nil {
				t.Fatalf("seed README: %v", err)
			}

			updated, err := UpdateOpenScrapingReadme(readmePath, snap, "benchmarks/open-scraping/results/daily/2026-12-14.json")
			if err == nil {
				t.Fatalf("expected error for %s, got nil", tc.name)
			}
			if updated {
				t.Fatalf("expected updated=false for %s", tc.name)
			}
			got, _ := os.ReadFile(readmePath)
			if string(got) != tc.body {
				t.Fatalf("README modified despite error (%s)", tc.name)
			}
		})
	}
}

func TestGitPublisherUpdatesReadmeInSameCommitAndSkipsIncompleteRun(t *testing.T) {
	if _, err := exec.LookPath("git"); err != nil {
		t.Skip("git binary not installed")
	}

	tmp := t.TempDir()
	bareRepo := filepath.Join(tmp, "origin.git")
	seedWork := filepath.Join(tmp, "seed")

	runGitCmd(t, tmp, "init", "--bare", "--initial-branch=main", bareRepo)
	runGitCmd(t, tmp, "clone", bareRepo, seedWork)
	runGitCmd(t, seedWork, "config", "user.name", "Test Seed")
	runGitCmd(t, seedWork, "config", "user.email", "seed@example.com")

	prefix := "# Proxier Benchmarks\n\n## Open Scraping — Latest Results\n\n"
	suffix := "\n\n## Licensing\n\nMIT / CC BY 4.0\n"
	initialReadme := prefix + OpenScrapingResultsStartMarker + "\ninitial table\n" + OpenScrapingResultsEndMarker + suffix

	if err := os.WriteFile(filepath.Join(seedWork, "README.md"), []byte(initialReadme), 0o644); err != nil {
		t.Fatalf("write seed README: %v", err)
	}
	snapDir := filepath.Join(seedWork, "benchmarks", "open-scraping", "results", "daily")
	if err := os.MkdirAll(snapDir, 0o755); err != nil {
		t.Fatalf("mkdir seed daily dir: %v", err)
	}
	if err := os.WriteFile(filepath.Join(snapDir, "2026-12-12.json"), []byte(`{"date":"2026-12-12"}`+"\n"), 0o644); err != nil {
		t.Fatalf("write prior snapshot: %v", err)
	}
	runGitCmd(t, seedWork, "add", ".")
	runGitCmd(t, seedWork, "commit", "-m", "chore: seed repo")
	runGitCmd(t, seedWork, "push", "origin", "HEAD:main")

	pub, err := NewGitPublisher(GitPublisherConfig{
		RepoURL:       bareRepo,
		Branch:        "main",
		BotName:       "proxier-benchmark-bot",
		BotEmail:      "bot@proxier.com",
		RetentionDays: 30,
		TempRoot:      tmp,
	})
	if err != nil {
		t.Fatalf("NewGitPublisher error: %v", err)
	}

	// 1. Complete run: must update README.md and commit both snapshot JSON and README.md together.
	completeSnap := makeCompleteSampleSnapshot(t, "2026-12-14")
	if err := pub.PublishDailySnapshot(context.Background(), completeSnap); err != nil {
		t.Fatalf("PublishDailySnapshot (complete) error: %v", err)
	}

	changedFiles := strings.TrimSpace(runGitCmd(t, bareRepo, "show", "--pretty=", "--name-only", "main"))
	if !strings.Contains(changedFiles, "benchmarks/open-scraping/results/daily/2026-12-14.json") {
		t.Fatalf("commit missing snapshot JSON:\n%s", changedFiles)
	}
	if !strings.Contains(changedFiles, "README.md") {
		t.Fatalf("commit missing README.md in same commit:\n%s", changedFiles)
	}

	readmeAfterComplete := runGitCmd(t, bareRepo, "show", "main:README.md")
	if !strings.HasPrefix(readmeAfterComplete, prefix+OpenScrapingResultsStartMarker+"\n") {
		t.Fatalf("README prefix altered:\n%s", readmeAfterComplete)
	}
	if !strings.HasSuffix(readmeAfterComplete, "\n"+OpenScrapingResultsEndMarker+suffix) {
		t.Fatalf("README suffix altered:\n%s", readmeAfterComplete)
	}
	if !strings.Contains(readmeAfterComplete, "Run of 2026-12-14 · methodology v1.1 · 4 sites") {
		t.Fatalf("README missing rendered run header:\n%s", readmeAfterComplete)
	}
	if !strings.Contains(readmeAfterComplete, "| 3 | Chrome (control) | 75.0% (3/4) | 13.6 | 608 |") {
		t.Fatalf("README missing Chrome control row:\n%s", readmeAfterComplete)
	}

	// 2. Incomplete run next day: snapshot JSON commits, but README.md stays byte-for-byte unchanged.
	incompleteSnap := makeCompleteSampleSnapshot(t, "2026-12-15")
	incompleteSnap.Attempts = incompleteSnap.Attempts[:len(incompleteSnap.Attempts)-1]
	if err := pub.PublishDailySnapshot(context.Background(), incompleteSnap); err != nil {
		t.Fatalf("PublishDailySnapshot (incomplete) error: %v", err)
	}

	incompleteCommitFiles := strings.TrimSpace(runGitCmd(t, bareRepo, "show", "--pretty=", "--name-only", "main"))
	if !strings.Contains(incompleteCommitFiles, "benchmarks/open-scraping/results/daily/2026-12-15.json") {
		t.Fatalf("incomplete commit missing snapshot JSON:\n%s", incompleteCommitFiles)
	}
	if strings.Contains(incompleteCommitFiles, "README.md") {
		t.Fatalf("incomplete commit unexpectedly touched README.md:\n%s", incompleteCommitFiles)
	}

	readmeAfterIncomplete := runGitCmd(t, bareRepo, "show", "main:README.md")
	if readmeAfterIncomplete != readmeAfterComplete {
		t.Fatalf("README changed on incomplete run:\n--- got ---\n%s\n--- want ---\n%s", readmeAfterIncomplete, readmeAfterComplete)
	}

	// 3. Incomplete run with zero CompletedAt (even if attempt slice looks full): README must stay unchanged.
	uncompletedSnap := makeCompleteSampleSnapshot(t, "2026-12-16")
	uncompletedSnap.CompletedAt = time.Time{}
	if err := pub.PublishDailySnapshot(context.Background(), uncompletedSnap); err != nil {
		t.Fatalf("PublishDailySnapshot (zero completed_at) error: %v", err)
	}
	uncompletedCommitFiles := strings.TrimSpace(runGitCmd(t, bareRepo, "show", "--pretty=", "--name-only", "main"))
	if !strings.Contains(uncompletedCommitFiles, "benchmarks/open-scraping/results/daily/2026-12-16.json") {
		t.Fatalf("zero completed_at commit missing snapshot JSON:\n%s", uncompletedCommitFiles)
	}
	if strings.Contains(uncompletedCommitFiles, "README.md") {
		t.Fatalf("zero completed_at commit unexpectedly touched README.md:\n%s", uncompletedCommitFiles)
	}
	if got := runGitCmd(t, bareRepo, "show", "main:README.md"); got != readmeAfterComplete {
		t.Fatalf("README changed on zero completed_at run:\n--- got ---\n%s\n--- want ---\n%s", got, readmeAfterComplete)
	}
}

func TestGitPublisherPreservesSameDayLinkedSnapshotAndEnforcesSeedRoster(t *testing.T) {
	if _, err := exec.LookPath("git"); err != nil {
		t.Skip("git binary not installed")
	}

	tmp := t.TempDir()
	bareRepo := filepath.Join(tmp, "origin.git")
	seedWork := filepath.Join(tmp, "seed")

	runGitCmd(t, tmp, "init", "--bare", "--initial-branch=main", bareRepo)
	runGitCmd(t, tmp, "clone", bareRepo, seedWork)
	runGitCmd(t, seedWork, "config", "user.name", "Test Seed")
	runGitCmd(t, seedWork, "config", "user.email", "seed@example.com")

	initialReadme := "# Proxier Benchmarks\n\n" + OpenScrapingResultsStartMarker + "\nplaceholder\n" + OpenScrapingResultsEndMarker + "\n"
	if err := os.WriteFile(filepath.Join(seedWork, "README.md"), []byte(initialReadme), 0o644); err != nil {
		t.Fatalf("write seed README: %v", err)
	}
	seedsDir := filepath.Join(seedWork, "benchmarks", "open-scraping", "seeds")
	if err := os.MkdirAll(seedsDir, 0o755); err != nil {
		t.Fatalf("mkdir seeds dir: %v", err)
	}
	seedContenders := `[
  {"slug":"invisible-playwright","enabled":true},
  {"slug":"wreq","enabled":true},
  {"slug":"chrome-cdp","enabled":true},
  {"slug":"zero-pass-tool","enabled":true},
  {"slug":"disabled-tool","enabled":false}
]`
	seedTargets := `[
  {"domain":"site-a.example","enabled":true},
  {"domain":"site-b.example","enabled":true},
  {"domain":"site-c.example","enabled":true},
  {"domain":"site-d.example","enabled":true},
  {"domain":"disabled.example","enabled":false}
]`
	if err := os.WriteFile(filepath.Join(seedsDir, "contenders.json"), []byte(seedContenders), 0o644); err != nil {
		t.Fatalf("write seed contenders: %v", err)
	}
	if err := os.WriteFile(filepath.Join(seedsDir, "targets.json"), []byte(seedTargets), 0o644); err != nil {
		t.Fatalf("write seed targets: %v", err)
	}
	runGitCmd(t, seedWork, "add", ".")
	runGitCmd(t, seedWork, "commit", "-m", "chore: seed repo with roster and targets")
	runGitCmd(t, seedWork, "push", "origin", "HEAD:main")

	pub, err := NewGitPublisher(GitPublisherConfig{
		RepoURL:       bareRepo,
		Branch:        "main",
		BotName:       "proxier-benchmark-bot",
		BotEmail:      "bot@proxier.com",
		RetentionDays: 30,
		TempRoot:      tmp,
	})
	if err != nil {
		t.Fatalf("NewGitPublisher error: %v", err)
	}

	// Publish complete 2026-12-14 run covering all 4 enabled seed contenders x 4 enabled seed targets.
	completeSnap := makeCompleteSampleSnapshot(t, "2026-12-14")
	if err := pub.PublishDailySnapshot(context.Background(), completeSnap); err != nil {
		t.Fatalf("PublishDailySnapshot (complete) error: %v", err)
	}
	completeHead := strings.TrimSpace(runGitCmd(t, bareRepo, "rev-parse", "main"))
	completeJSON := runGitCmd(t, bareRepo, "show", "main:benchmarks/open-scraping/results/daily/2026-12-14.json")
	completeReadme := runGitCmd(t, bareRepo, "show", "main:README.md")

	// 1. Same-day incomplete run (missing an entire tool): must NOT overwrite the linked 2026-12-14.json or README.md.
	missingToolSameDay := makeCompleteSampleSnapshot(t, "2026-12-14")
	missingToolSameDay.RunID = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"
	var keptContenders []ContenderSummary
	for _, c := range missingToolSameDay.Contenders {
		if c.ContenderSlug != "wreq" {
			keptContenders = append(keptContenders, c)
		}
	}
	var keptAttempts []AttemptRecord
	for _, a := range missingToolSameDay.Attempts {
		if a.ContenderSlug != "wreq" {
			keptAttempts = append(keptAttempts, a)
		}
	}
	missingToolSameDay.Contenders = keptContenders
	missingToolSameDay.Attempts = keptAttempts

	if err := pub.PublishDailySnapshot(context.Background(), missingToolSameDay); err != nil {
		t.Fatalf("PublishDailySnapshot (same-day missing tool) error: %v", err)
	}
	if head := strings.TrimSpace(runGitCmd(t, bareRepo, "rev-parse", "main")); head != completeHead {
		t.Fatalf("same-day incomplete run pushed a new commit (%s != %s)", head, completeHead)
	}
	if gotJSON := runGitCmd(t, bareRepo, "show", "main:benchmarks/open-scraping/results/daily/2026-12-14.json"); gotJSON != completeJSON {
		t.Fatal("same-day incomplete run overwrote README-linked 2026-12-14.json")
	}
	if gotReadme := runGitCmd(t, bareRepo, "show", "main:README.md"); gotReadme != completeReadme {
		t.Fatal("same-day incomplete run altered README.md")
	}

	// 2. Next-day run missing an entire site (3 of 4 seed targets, all rollups adjusted consistently):
	// seed targets guard must reject it as incomplete and leave README.md unchanged.
	missingSiteNextDay := makeCompleteSampleSnapshot(t, "2026-12-15")
	var threeSiteAttempts []AttemptRecord
	for _, a := range missingSiteNextDay.Attempts {
		if a.Domain != "site-d.example" {
			threeSiteAttempts = append(threeSiteAttempts, a)
		}
	}
	missingSiteNextDay.Attempts = threeSiteAttempts
	for i := range missingSiteNextDay.Contenders {
		c := &missingSiteNextDay.Contenders[i]
		p, b, e := 0, 0, 0
		for _, a := range threeSiteAttempts {
			if a.ContenderSlug != c.ContenderSlug {
				continue
			}
			switch a.Verdict {
			case "pass":
				p++
			case "blocked":
				b++
			default:
				e++
			}
		}
		c.TotalAttempts = p + b + e
		c.PassCount = p
		c.BlockedCount = b
		c.ErrorCount = e
		c.SuccessRate = (float64(p) / float64(c.TotalAttempts)) * 100.0
	}

	if err := pub.PublishDailySnapshot(context.Background(), missingSiteNextDay); err != nil {
		t.Fatalf("PublishDailySnapshot (next-day missing site) error: %v", err)
	}
	if gotReadme := runGitCmd(t, bareRepo, "show", "main:README.md"); gotReadme != completeReadme {
		t.Fatal("next-day run missing a seed site unexpectedly updated README.md")
	}

	// 3. README moves to a newer date (2026-12-16) and a new site is enabled on the incoming run's catalog:
	// an incomplete retry for historical 2026-12-14 must still NOT overwrite the previously complete 2026-12-14.json.
	newerComplete := makeCompleteSampleSnapshot(t, "2026-12-16")
	if err := pub.PublishDailySnapshot(context.Background(), newerComplete); err != nil {
		t.Fatalf("PublishDailySnapshot (2026-12-16 complete) error: %v", err)
	}
	headAfterNewer := strings.TrimSpace(runGitCmd(t, bareRepo, "rev-parse", "main"))

	incompleteHistoricalRetry := makeCompleteSampleSnapshot(t, "2026-12-14")
	incompleteHistoricalRetry.RunID = "cccccccc-cccc-cccc-cccc-cccccccccccc"
	incompleteHistoricalRetry.ExpectedContenders = []string{"invisible-playwright", "wreq", "chrome-cdp", "zero-pass-tool"}
	incompleteHistoricalRetry.ExpectedDomains = []string{"site-a.example", "site-b.example", "site-c.example", "site-d.example", "newly-added-site.example"}
	if err := pub.PublishDailySnapshot(context.Background(), incompleteHistoricalRetry); err != nil {
		t.Fatalf("PublishDailySnapshot (incomplete historical retry after catalog expansion) error: %v", err)
	}
	if head := strings.TrimSpace(runGitCmd(t, bareRepo, "rev-parse", "main")); head != headAfterNewer {
		t.Fatalf("incomplete historical retry pushed a commit (%s != %s)", head, headAfterNewer)
	}
	if gotJSON := runGitCmd(t, bareRepo, "show", "main:benchmarks/open-scraping/results/daily/2026-12-14.json"); gotJSON != completeJSON {
		t.Fatal("incomplete historical retry overwrote previously complete 2026-12-14.json after catalog expansion")
	}
}
