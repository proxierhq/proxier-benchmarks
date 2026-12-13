package adapter

import (
	"bufio"
	"encoding/json"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"testing"
)

// forbiddenWaitPattern catches adapter-local sleeps, waits, and readiness overrides
// outside adapters/_shared/. Every legitimate exception must be explicitly listed
// in allowedReadinessExceptions with a concise justification.
var forbiddenWaitPattern = regexp.MustCompile(
	`time\.sleep\(|asyncio\.sleep\(|wait_for_timeout\(|waitForTimeout\(|setTimeout\(|max_wait|wait_until|waitUntil|networkidle|network_idle|delay_before_return_html|sb\.cdp\.sleep\(|sb\.cdp\.page\.wait\(`,
)

type allowRule struct {
	substring string
	reason    string
}

// allowedReadinessExceptions enumerates the exact documented code lines permitted
// to match forbiddenWaitPattern outside adapters/_shared/. Any unlisted sleep,
// fixed wait, or readiness override fails CI immediately.
var allowedReadinessExceptions = map[string][]allowRule{
	"botasaurus/app.py": {
		{substring: "time.sleep(sleep_s)", reason: "bounded navigation-retry or CHALLENGE_SETTLE_MAX_SEC poll step"},
		{substring: "drain_step=lambda step: time.sleep(step)", reason: "shared wait_for_cdp_readiness_sync drain callback"},
	},
	"camoufox/app.py": {
		{substring: "time.sleep(0.5)", reason: "conditional proxy GeoIP lookup retry backoff (up to 3 tries)"},
	},
	"chrome-cdp/app.py": {
		{substring: "time.sleep(0.1)", reason: "browser startup CDP port poll or process-group reap"},
	},
	"clearcote/app.py": {
		{substring: "time.sleep(0.5)", reason: "conditional proxy GeoIP lookup retry backoff (up to 3 tries)"},
	},
	"cloakbrowser/app.py": {
		{substring: "time.sleep(0.5)", reason: "conditional proxy GeoIP lookup retry backoff (up to 3 tries)"},
	},
	"crawl4ai/app.py": {
		{substring: `await page.wait_for_load_state("networkidle", timeout=settle_ms)`, reason: "fallback settle bounded by compute_settle_timeout_ms when request listeners are absent"},
		{substring: "await page.wait_for_timeout(step_ms)", reason: "CHALLENGE_SETTLE_MAX_SEC 1s challenge poll step"},
		{substring: "await asyncio.sleep(step_ms / 1000.0)", reason: "CHALLENGE_SETTLE_MAX_SEC 1s challenge poll fallback"},
		{substring: `wait_until="domcontentloaded"`, reason: "Crawl4AI hands off to _after_goto which runs shared LOAD_CAP_MS load + settle"},
		{substring: "delay_before_return_html=0.0", reason: "explicitly disables Crawl4AI default fixed post-load delay"},
	},
	"crawlee-js/app.mjs": {
		{substring: `gotoOptions.waitUntil = "load"`, reason: "aligns Crawlee goto wait condition with shared load policy"},
	},
	"firecrawl/app.mjs": {
		{substring: "const timer = setTimeout(() => controller.abort(), timeoutMs)", reason: "HTTP request AbortController timeout"},
		{substring: "const timer = setTimeout(() => controller.abort(), cleanupBarrierTimeoutMs)", reason: "cleanup barrier AbortController timeout"},
	},
	"invisible-playwright/app.py": {
		{substring: "time.sleep(0.5)", reason: "conditional proxy GeoIP lookup retry backoff (up to 3 tries)"},
	},
	"lightpanda/app.mjs": {
		{substring: "await new Promise((r) => setTimeout(r, 75))", reason: "browser startup CDP port readiness poll"},
		{substring: "timer = setTimeout(() => {", reason: "withTimeout hard-deadline race wrapper"},
		{substring: `waitUntil: "load"`, reason: "aligns Puppeteer goto wait condition with shared load policy"},
		{substring: "await new Promise((r) => setTimeout(r, stepMs))", reason: "CHALLENGE_SETTLE_MAX_MS 1s challenge poll step"},
		{substring: "const t = setTimeout(() => {", reason: "child process SIGKILL teardown grace timer"},
	},
	"obscura/app.py": {
		{substring: "time.sleep(0.05)", reason: "browser startup CDP port readiness poll"},
		{substring: "time.sleep(0.1)", reason: "process-group SIGKILL reap pause"},
		{substring: "network_idle_fired", reason: "tracks Obscura Page.lifecycleEvent(networkIdle) for shared wait_for_cdp_readiness_sync"},
		{substring: "is_network_idle=_is_obscura_idle", reason: "passes idle predicate into shared wait_for_cdp_readiness_sync"},
	},
	"scrapling/app.py": {
		{substring: `"network_idle": False`, reason: "explicitly disables Scrapling unbounded network_idle wait"},
	},
	"seleniumbase/app.py": {
		{substring: "sb.cdp.sleep(sleep_s)", reason: "bounded navigation-retry wait"},
		{substring: "sb.cdp.sleep(min(0.25, rem))", reason: "bounded HTML fallback retry wait"},
		{substring: "loop.run_until_complete(asyncio.sleep(step))", reason: "pumps CDP asyncio loop inside shared wait_for_cdp_readiness_sync"},
		{substring: "sb.cdp.sleep(step)", reason: "shared drain fallback or CHALLENGE_SETTLE_MAX_SEC poll step"},
	},
	"zendriver/app.py": {
		{substring: "await asyncio.sleep(sleep_s)", reason: "bounded navigation-retry or CHALLENGE_SETTLE_MAX_SEC poll step"},
		{substring: "await asyncio.sleep(step)", reason: "shared wait_for_cdp_readiness_async settle step"},
	},
}

func isCommentLine(trimmed string, isPython bool) bool {
	if trimmed == "" {
		return true
	}
	if isPython {
		return strings.HasPrefix(trimmed, "#")
	}
	return strings.HasPrefix(trimmed, "//") || strings.HasPrefix(trimmed, "*") || strings.HasPrefix(trimmed, "/*")
}

func TestAdapterReadinessPolicyGuard(t *testing.T) {
	root := repoRoot(t)
	adaptersDir := filepath.Join(root, "adapters")

	entries, err := os.ReadDir(adaptersDir)
	if err != nil {
		t.Fatalf("read adapters dir: %v", err)
	}

	usedRules := map[string]map[string]bool{}
	for rel, rules := range allowedReadinessExceptions {
		usedRules[rel] = map[string]bool{}
		for _, r := range rules {
			usedRules[rel][r.substring] = false
		}
	}

	for _, entry := range entries {
		if !entry.IsDir() || entry.Name() == "_shared" {
			continue
		}
		for _, name := range []string{"app.py", "app.mjs"} {
			fullPath := filepath.Join(adaptersDir, entry.Name(), name)
			f, err := os.Open(fullPath)
			if err != nil {
				if os.IsNotExist(err) {
					continue
				}
				t.Fatalf("open %s: %v", fullPath, err)
			}
			rel := entry.Name() + "/" + name
			isPy := strings.HasSuffix(name, ".py")
			rules := allowedReadinessExceptions[rel]

			scanner := bufio.NewScanner(f)
			lineNo := 0
			for scanner.Scan() {
				lineNo++
				line := scanner.Text()
				trimmed := strings.TrimSpace(line)
				if isCommentLine(trimmed, isPy) {
					continue
				}
				if !forbiddenWaitPattern.MatchString(line) {
					continue
				}
				matched := false
				for _, rule := range rules {
					if strings.Contains(line, rule.substring) {
						matched = true
						usedRules[rel][rule.substring] = true
						break
					}
				}
				if !matched {
					t.Errorf(
						"%s:%d contains disallowed adapter-local wait/sleep/readiness pattern: %q\n"+
							"Use the shared readiness policy in adapters/_shared/py_runtime.py or node_runtime.mjs (or document a justified exception in readiness_policy_test.go).",
						rel, lineNo, trimmed,
					)
				}
			}
			if scanErr := scanner.Err(); scanErr != nil {
				_ = f.Close()
				t.Fatalf("scan %s: %v", fullPath, scanErr)
			}
			_ = f.Close()
		}
	}

	// Ensure no stale entries linger in allowedReadinessExceptions.
	var stale []string
	for rel, m := range usedRules {
		for sub, used := range m {
			if !used {
				stale = append(stale, rel+": "+sub)
			}
		}
	}
	sort.Strings(stale)
	for _, s := range stale {
		t.Errorf("stale allowlist entry in allowedReadinessExceptions (remove it): %s", s)
	}
}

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

	sharedTokens := []string{
		"navigate_and_capture_playwright_sync",
		"navigate_and_capture_playwright_async",
		"wait_for_cdp_readiness_sync",
		"wait_for_cdp_readiness_async",
		"navigateAndCapturePlaywright",
		"waitForNetworkQuiet",
	}

	for _, c := range contenders {
		if c.Kind != "browser" || c.Slug == "firecrawl" {
			continue
		}
		var srcPath string
		for _, candidate := range []string{"app.py", "app.mjs"} {
			p := filepath.Join(root, "adapters", c.Slug, candidate)
			if _, statErr := os.Stat(p); statErr == nil {
				srcPath = p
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
		src := string(raw)
		usesShared := false
		for _, tok := range sharedTokens {
			if strings.Contains(src, tok) {
				usesShared = true
				break
			}
		}
		if !usesShared {
			t.Errorf("browser adapter %q (%s) must use the shared readiness policy from _shared", c.Slug, srcPath)
		}
	}

	// Verify Crawl4AI enforces zero fixed return delay and isolated subprocess lifecycle.
	c4aBytes, err := os.ReadFile(filepath.Join(root, "adapters", "crawl4ai", "app.py"))
	if err != nil {
		t.Fatalf("read crawl4ai/app.py: %v", err)
	}
	c4aSrc := string(c4aBytes)
	if !strings.Contains(c4aSrc, "delay_before_return_html=0.0") {
		t.Errorf("crawl4ai/app.py must set delay_before_return_html=0.0")
	}
	if !strings.Contains(c4aSrc, "run_scrape_in_subprocess") {
		t.Errorf("crawl4ai/app.py must run scrapes via run_scrape_in_subprocess for lifecycle parity")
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
