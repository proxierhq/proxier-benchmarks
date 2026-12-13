package adapter

import (
	"encoding/json"
	"io/fs"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"testing"
)

// forbiddenWaitPattern catches adapter-local sleeps, waits, and readiness overrides
// outside adapters/_shared/ — including multiline calls, aliased sleep imports/calls,
// and direct wait_for_load_state / waitForLoadState invocations.
var forbiddenWaitPattern = regexp.MustCompile(
	`(?s)(?:from\s+(?:time|asyncio)\s+import\s*(?:\([^)]*\bsleep\b[^)]*\)|[^\n]*\bsleep\b)|\b(?:time|asyncio)\s*\.\s*sleep\s*\(|\bsleep\s*\(|wait_for_timeout\s*\(|waitForTimeout\s*\(|setTimeout\s*\(|wait_for_load_state\s*\(|waitForLoadState\s*\(|\bmax_wait\b|\bwait_until\b|\bwaitUntil\b|networkidle|\bnetwork_idle\b|\bdelay_before_return_html\b|sb\s*\.\s*cdp\s*\.\s*sleep\s*\(|sb\s*\.\s*cdp\s*\.\s*page\s*\.\s*wait\s*\()`,
)

type allowRule struct {
	// exactLine must match the ENTIRE trimmed source line (preventing smuggled extra
	// calls on the same line or multiline bypasses).
	exactLine string
	reason    string
}

// allowedReadinessExceptions enumerates the exact single-line statements permitted
// to match forbiddenWaitPattern outside adapters/_shared/. Any unlisted sleep,
// multiline wait, aliased sleep import, or readiness override fails CI immediately.
var allowedReadinessExceptions = map[string][]allowRule{
	"botasaurus/app.py": {
		{exactLine: "time.sleep(sleep_s)", reason: "bounded navigation-retry or CHALLENGE_SETTLE_MAX_SEC poll step"},
		{exactLine: "drain_step=lambda step: time.sleep(step),", reason: "shared wait_for_cdp_readiness_sync drain callback"},
	},
	"camoufox/app.py": {
		{exactLine: "time.sleep(0.5)", reason: "conditional proxy GeoIP lookup retry backoff (up to 3 tries)"},
	},
	"chrome-cdp/app.py": {
		{exactLine: "time.sleep(0.1)", reason: "browser startup CDP port poll or process-group reap"},
	},
	"clearcote/app.py": {
		{exactLine: "time.sleep(0.5)", reason: "conditional proxy GeoIP lookup retry backoff (up to 3 tries)"},
	},
	"cloakbrowser/app.py": {
		{exactLine: "time.sleep(0.5)", reason: "conditional proxy GeoIP lookup retry backoff (up to 3 tries)"},
	},
	"crawl4ai/app.py": {
		{exactLine: `await page.wait_for_load_state("load", timeout=load_budget_ms)`, reason: "Crawl4AI _after_goto shared LOAD_CAP_MS load wait"},
		{exactLine: `await page.wait_for_load_state("networkidle", timeout=settle_ms)`, reason: "fallback settle bounded by compute_settle_timeout_ms when request listeners are absent"},
		{exactLine: "await page.wait_for_timeout(step_ms)", reason: "CHALLENGE_SETTLE_MAX_SEC 1s challenge poll step"},
		{exactLine: "await asyncio.sleep(step_ms / 1000.0)", reason: "CHALLENGE_SETTLE_MAX_SEC 1s challenge poll fallback"},
		{exactLine: `await page.wait_for_load_state("load", timeout=min(3000, load_rem))`, reason: "CHALLENGE_SETTLE_MAX_SEC post-navigation load wait"},
		{exactLine: `wait_until="domcontentloaded",`, reason: "Crawl4AI hands off to _after_goto which runs shared LOAD_CAP_MS load + settle"},
		{exactLine: "delay_before_return_html=0.0,", reason: "explicitly disables Crawl4AI default fixed post-load delay"},
	},
	"crawlee-js/app.mjs": {
		{exactLine: `gotoOptions.waitUntil = "load";`, reason: "aligns Crawlee goto wait condition with shared load policy"},
	},
	"firecrawl/app.mjs": {
		{exactLine: "const timer = setTimeout(() => controller.abort(), timeoutMs);", reason: "HTTP request AbortController timeout"},
		{exactLine: "const timer = setTimeout(() => controller.abort(), cleanupBarrierTimeoutMs);", reason: "cleanup barrier AbortController timeout"},
	},
	"firecrawl/proxy_gateway.mjs": {
		{exactLine: "deadlineTimer = setTimeout(() => {", reason: "upstream proxy CONNECT handshake hard deadline"},
		{exactLine: "await new Promise((resolve) => setTimeout(resolve, remaining));", reason: "session teardown tunnel drain timer"},
	},
	"invisible-playwright/app.py": {
		{exactLine: "time.sleep(0.5)", reason: "conditional proxy GeoIP lookup retry backoff (up to 3 tries)"},
	},
	"lightpanda/app.mjs": {
		{exactLine: "await new Promise((r) => setTimeout(r, 75));", reason: "browser startup CDP port readiness poll"},
		{exactLine: "timer = setTimeout(() => {", reason: "withTimeout hard-deadline race wrapper"},
		{exactLine: `waitUntil: "load",`, reason: "aligns Puppeteer goto wait condition with shared load policy"},
		{exactLine: "await new Promise((r) => setTimeout(r, stepMs));", reason: "CHALLENGE_SETTLE_MAX_MS 1s challenge poll step"},
		{exactLine: "const t = setTimeout(() => {", reason: "child process SIGKILL teardown grace timer"},
	},
	"obscura/app.py": {
		{exactLine: "time.sleep(0.05)", reason: "browser startup CDP port readiness poll"},
		{exactLine: "time.sleep(0.1)", reason: "process-group SIGKILL reap pause"},
	},
	"scrapling/app.py": {
		{exactLine: `"network_idle": False,`, reason: "explicitly disables Scrapling unbounded network_idle wait"},
	},
	"seleniumbase/app.py": {
		{exactLine: "sb.cdp.sleep(sleep_s)", reason: "bounded navigation-retry wait"},
		{exactLine: "sb.cdp.sleep(min(0.25, rem))", reason: "bounded HTML fallback retry wait"},
		{exactLine: "loop.run_until_complete(asyncio.sleep(step))", reason: "pumps CDP asyncio loop inside shared wait_for_cdp_readiness_sync"},
		{exactLine: "sb.cdp.sleep(step)", reason: "shared drain fallback or CHALLENGE_SETTLE_MAX_SEC poll step"},
	},
	"zendriver/app.py": {
		{exactLine: "await asyncio.sleep(sleep_s)", reason: "bounded navigation-retry or CHALLENGE_SETTLE_MAX_SEC poll step"},
		{exactLine: "await asyncio.sleep(step)", reason: "shared wait_for_cdp_readiness_async settle step"},
	},
}

var (
	jsBlockCommentRe = regexp.MustCompile(`(?s)/\*.*?\*/`)
	pyTripleDoubleRe = regexp.MustCompile(`(?s)""".*?"""`)
	pyTripleSingleRe = regexp.MustCompile(`(?s)'''.*?'''`)
)

func stripInlineComment(line string, isPython bool) string {
	var quote byte
	escaped := false
	for i := 0; i < len(line); i++ {
		ch := line[i]
		if quote != 0 {
			if escaped {
				escaped = false
				continue
			}
			if ch == '\\' {
				escaped = true
				continue
			}
			if ch == quote {
				quote = 0
			}
			continue
		}
		if ch == '"' || ch == '\'' || (!isPython && ch == '`') {
			quote = ch
			continue
		}
		if isPython && ch == '#' {
			return line[:i]
		}
		if !isPython && ch == '/' && i+1 < len(line) && line[i+1] == '/' {
			return line[:i]
		}
	}
	return line
}

func stripSourceComments(src string, isPython bool) string {
	preserveNewlines := func(m string) string {
		return strings.Repeat("\n", strings.Count(m, "\n"))
	}
	if isPython {
		src = pyTripleDoubleRe.ReplaceAllStringFunc(src, preserveNewlines)
		src = pyTripleSingleRe.ReplaceAllStringFunc(src, preserveNewlines)
	} else {
		src = jsBlockCommentRe.ReplaceAllStringFunc(src, preserveNewlines)
	}
	lines := strings.Split(src, "\n")
	for i, line := range lines {
		lines[i] = stripInlineComment(line, isPython)
	}
	return strings.Join(lines, "\n")
}

func isAdapterTestFile(name string) bool {
	return strings.HasPrefix(name, "test_") ||
		strings.HasSuffix(name, "_test.py") ||
		strings.HasSuffix(name, ".test.mjs") ||
		strings.HasSuffix(name, ".test.js")
}

func TestAdapterReadinessPolicyGuard(t *testing.T) {
	root := repoRoot(t)
	adaptersDir := filepath.Join(root, "adapters")

	usedRules := map[string]map[string]bool{}
	for rel, rules := range allowedReadinessExceptions {
		usedRules[rel] = map[string]bool{}
		for _, r := range rules {
			usedRules[rel][r.exactLine] = false
		}
	}

	err := filepath.WalkDir(adaptersDir, func(path string, d fs.DirEntry, walkErr error) error {
		if walkErr != nil {
			return walkErr
		}
		if d.IsDir() {
			name := d.Name()
			if name == "_shared" || name == "node_modules" || name == "__pycache__" || name == "target" {
				return filepath.SkipDir
			}
			return nil
		}
		name := d.Name()
		isPy := strings.HasSuffix(name, ".py")
		isJS := strings.HasSuffix(name, ".mjs") || strings.HasSuffix(name, ".js")
		if (!isPy && !isJS) || isAdapterTestFile(name) {
			return nil
		}

		rel, relErr := filepath.Rel(adaptersDir, path)
		if relErr != nil {
			return relErr
		}
		rel = filepath.ToSlash(rel)

		rawBytes, readErr := os.ReadFile(path)
		if readErr != nil {
			return readErr
		}
		cleaned := stripSourceComments(string(rawBytes), isPy)
		lines := strings.Split(cleaned, "\n")
		rules := allowedReadinessExceptions[rel]

		matches := forbiddenWaitPattern.FindAllStringIndex(cleaned, -1)
		for _, loc := range matches {
			matchedText := cleaned[loc[0]:loc[1]]
			startLine := strings.Count(cleaned[:loc[0]], "\n") + 1
			if strings.Contains(matchedText, "\n") {
				t.Errorf(
					"%s:%d contains disallowed multiline wait/sleep/readiness pattern: %q\n"+
						"Use the shared readiness policy in adapters/_shared/py_runtime.py or node_runtime.mjs.",
					rel, startLine, strings.TrimSpace(matchedText),
				)
				continue
			}

			trimmedLine := strings.TrimSpace(lines[startLine-1])
			allowed := false
			for _, rule := range rules {
				if trimmedLine == rule.exactLine {
					allowed = true
					usedRules[rel][rule.exactLine] = true
					break
				}
			}
			if !allowed {
				t.Errorf(
					"%s:%d contains disallowed adapter-local wait/sleep/readiness pattern: %q\n"+
						"Use the shared readiness policy in adapters/_shared/py_runtime.py or node_runtime.mjs (or document an exact-line exception in readiness_policy_test.go).",
					rel, startLine, trimmedLine,
				)
			}
		}
		return nil
	})
	if err != nil {
		t.Fatalf("walk adapters dir: %v", err)
	}

	// Ensure no stale entries linger in allowedReadinessExceptions.
	var stale []string
	for rel, m := range usedRules {
		for exact, used := range m {
			if !used {
				stale = append(stale, rel+": "+exact)
			}
		}
	}
	sort.Strings(stale)
	for _, s := range stale {
		t.Errorf("stale allowlist entry in allowedReadinessExceptions (remove it): %s", s)
	}
}

var sharedReadinessCallRe = regexp.MustCompile(
	`\b(?:navigate_and_capture_playwright_sync|navigate_and_capture_playwright_async|wait_for_cdp_readiness_sync|wait_for_cdp_readiness_async|navigateAndCapturePlaywright|waitForNetworkQuiet)\s*\(`,
)

func TestBrowserAdaptersUseSharedReadinessPolicy(t *testing.T) {
	root := repoRoot(t)
	seedBytes, err := os.ReadFile(filepath.Join(root, "seeds", "contenders.json"))
	if err != nil {
		t.Fatalf("read seeds/contenders.json: %v", err)
	}
	var contenders []contenderSeed
	if err := json.Unmarshal(seedBytes, &contenders); err != nil {
		t.Fatalf("parse contenders.json: %v", err)
	}

	for _, c := range contenders {
		if c.Kind != "browser" || c.Slug == "firecrawl" {
			continue
		}
		var srcPath string
		var isPy bool
		for _, candidate := range []string{"app.py", "app.mjs"} {
			p := filepath.Join(root, "adapters", c.Slug, candidate)
			if _, statErr := os.Stat(p); statErr == nil {
				srcPath = p
				isPy = strings.HasSuffix(candidate, ".py")
				break
			}
		}
		if srcPath == "" {
			t.Fatalf("browser adapter %q missing app.py/app.mjs", c.Slug)
		}
		raw, err := os.ReadFile(srcPath)
		if err != nil {
			t.Fatalf("read %s: %v", srcPath, err)
		}
		cleaned := stripSourceComments(string(raw), isPy)
		if !sharedReadinessCallRe.MatchString(cleaned) {
			t.Errorf("browser adapter %q (%s) must invoke a shared readiness helper from _shared (not merely import it)", c.Slug, srcPath)
		}
	}

	// Verify Crawl4AI enforces zero fixed return delay and isolated subprocess lifecycle.
	c4aBytes, err := os.ReadFile(filepath.Join(root, "adapters", "crawl4ai", "app.py"))
	if err != nil {
		t.Fatalf("read crawl4ai/app.py: %v", err)
	}
	c4aCleaned := stripSourceComments(string(c4aBytes), true)
	if !strings.Contains(c4aCleaned, "delay_before_return_html=0.0") {
		t.Errorf("crawl4ai/app.py must set delay_before_return_html=0.0")
	}
	if !strings.Contains(c4aCleaned, "run_scrape_in_subprocess(") {
		t.Errorf("crawl4ai/app.py must invoke run_scrape_in_subprocess for lifecycle parity")
	}

	// Verify wreq default timeout is aligned at 60_000 ms.
	wreqBytes, err := os.ReadFile(filepath.Join(root, "adapters", "wreq", "src", "main.rs"))
	if err != nil {
		t.Fatalf("read wreq/src/main.rs: %v", err)
	}
	if !strings.Contains(string(wreqBytes), "const DEFAULT_TIMEOUT_MS: u64 = 60_000;") {
		t.Errorf("wreq/src/main.rs must align DEFAULT_TIMEOUT_MS to 60_000")
	}
}
