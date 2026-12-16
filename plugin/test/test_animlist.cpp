// Host test of MUAnimList's rule for the passes, second form (src\animlist_rule.h; D28, Part 1m item 3), and of the
// fix's choice, third form (D29, Part 1n item 2).
//   built and run by plugin\build_animlist.cmd
#include <cstdio>
#include <string>
#include "../src/animlist_rule.h"

using namespace animlist;

static int g_fail = 0;
static const char* const A = "Characters\\_Male\\IdleAnims";
static const char* const B = "Characters\\_1stPerson\\IdleAnims";
static const char* const C = "Creatures\\Giant Rat\\IdleAnims";

static Reading R2(int a, int b) { return Reading{{A, a}, {B, b}}; }

static void Check(const char* what, bool ok) {
	if (!ok) g_fail++;
	std::printf("%s %s\n", ok ? "ok  " : "FAIL", what);
}

static void ExpectNext(const char* what, Next got, Next want) {
	char line[256];
	std::snprintf(line, sizeof(line), "%s: got %s, want %s", what, NextName(got), NextName(want));
	Check(line, got == want);
}

// The passes of one start: readings before the cure (as found, and any other), then the passes until the rule
// ends. Returns the rule's last answer and the pass it came at.
struct Run {
	Next next = kGoOn;
	int at = 0;
};
static Run Passes(Book& book, const std::vector<Reading>& passes, int maxPasses) {
	Run run;
	for (size_t i = 0; i < passes.size(); i++) {
		run.next = book.AfterPass(passes[i], static_cast<int>(i) + 1, maxPasses);
		run.at = static_cast<int>(i) + 1;
		if (run.next != kGoOn) break;
	}
	return run;
}

int main() {
	{   // L1 03: 968 and 512 as found; passes 1317 512, 1292 512, 1317 512: done after pass 3
		Book b;
		b.Read(R2(968, 512));
		Run r = Passes(b, {R2(1317, 512), R2(1292, 512), R2(1317, 512), R2(1317, 258)}, 12);
		ExpectNext("L1 03", r.next, kDone);
		Check("L1 03 ends after pass 3 (pass 4 is never called)", r.at == 3);
	}
	{   // the first rule called L1 03's whole state away; the second keeps it: pass 3 is whole, not pass 4
		Book b;
		b.Read(R2(968, 512));
		Check("L1 03 pass 1 not whole (1317 read once)", b.AfterPass(R2(1317, 512), 1, 12) == kGoOn);
		Check("L1 03 pass 2 not whole (1292 below 1317)", b.AfterPass(R2(1292, 512), 2, 12) == kGoOn);
		Check("L1 03 pass 3 whole", b.AfterPass(R2(1317, 512), 3, 12) == kDone);
	}
	{   // whole as found, and pass 1 equals it in every entry: done after pass 1
		Book b;
		b.Read(R2(1317, 512));
		Run r = Passes(b, {R2(1317, 512), R2(1317, 512)}, 12);
		ExpectNext("whole as found, pass 1 equal", r.next, kDone);
		Check("whole as found ends after pass 1", r.at == 1);
	}
	{   // whole as found, pass 1 differs in one entry: it goes on
		Book b;
		b.Read(R2(1317, 512));
		ExpectNext("whole as found, pass 1 cuts the first person", b.AfterPass(R2(1317, 258), 1, 12), kGoOn);
		ExpectNext("then pass 2 equal to the found", b.AfterPass(R2(1317, 512), 2, 12), kDone);
	}
	{   // short as found, pass 1 whole: best read once, so pass 2 is needed
		Book b;
		b.Read(R2(378, 512));
		ExpectNext("short as found, pass 1", b.AfterPass(R2(1317, 512), 1, 12), kGoOn);
		ExpectNext("short as found, pass 2", b.AfterPass(R2(1317, 512), 2, 12), kDone);
	}
	{   // twelve passes that never agree: gave up, the entry named
		Book b;
		b.Read(R2(500, 512));
		std::vector<Reading> passes;
		for (int i = 0; i < 12; i++) passes.push_back(R2(1000 + 10 * i, 512));
		Run r = Passes(b, passes, 12);
		ExpectNext("twelve passes never agree", r.next, kGaveUp);
		Check("gave up at pass 12", r.at == 12);
		std::vector<std::string> nw = b.NotWhole(passes.back());
		Check("the entry named is the player's folder alone", nw.size() == 1 && nw[0] == A);
	}
	{   // a third entry (a creature's) below its best in the last pass: named, the two main folders not
		Book b;
		b.Read(Reading{{A, 1317}, {B, 512}, {C, 40}});
		std::vector<Reading> passes(12, Reading{{A, 1317}, {B, 512}, {C, 39}});
		Run r = Passes(b, passes, 12);
		ExpectNext("a creature's entry stays below its best", r.next, kGaveUp);
		std::vector<std::string> nw = b.NotWhole(passes.back());
		Check("the creature's entry named", nw.size() == 1 && nw[0] == C);
	}
	{   // an entry the book knows and a pass lacks: not whole
		Book b;
		b.Read(Reading{{A, 1317}, {B, 512}, {C, 40}});
		b.Read(Reading{{A, 1317}, {B, 512}, {C, 40}});
		ExpectNext("an entry missing from the pass", b.AfterPass(R2(1317, 512), 1, 12), kGoOn);
	}
	{   // readings before the cure count: the probe's passes read the best twice already
		Book b;
		b.Read(R2(968, 512));
		b.Read(R2(1317, 512));
		b.Read(R2(1317, 512));
		ExpectNext("best read twice before the cure, pass 1 whole", b.AfterPass(R2(1317, 512), 1, 12), kDone);
	}
	{   // a reader fault (-1) is never whole when the best is higher
		Book b;
		b.Read(R2(1317, 512));
		b.Read(R2(1317, 512));
		ExpectNext("a reader fault", b.AfterPass(R2(-1, 512), 1, 12), kGoOn);
	}
	{   // the cap below 1 counts as 1
		Book b;
		b.Read(R2(378, 512));
		ExpectNext("cap 0, one pass not whole", b.AfterPass(R2(1317, 512), 1, 0), kGaveUp);
	}
	{   // empty folders: zeros read twice are whole
		Book b;
		b.Read(R2(0, 0));
		ExpectNext("empty folders", b.AfterPass(R2(0, 0), 1, 12), kDone);
	}
	{   // the book's values
		Book b;
		b.Read(R2(968, 512));
		b.Read(R2(1317, 512));
		Check("best and the times read at it", b.Best(A) == 1317 && b.AtBest(A) == 1 && b.AtBest(B) == 2 &&
			b.Best(C) == -1 && !b.Known(C) && b.Size() == 2);
	}
	// ---- the fix's choice (D29, Part 1n item 2)
	{   // 9.70's run gives the right run
		unsigned char out[kFixLen] = {};
		bool w = ChooseFix(kStewieRun, out);
		Check("9.70's run: written", w && ClassifyFix(kStewieRun) == kFixStewie);
		Check("9.70's run: the right run out", SameBytes(out, kRightRun, kFixLen));
		const unsigned char want[kFixLen] = {0x8B, 0x41, 0x04, 0x0B, 0x01, 0x0F, 0x94, 0xC0, 0xC3, 0xCC, 0xCC};
		Check("the right run is D29's bytes", SameBytes(kRightRun, want, kFixLen));
	}
	{   // the right run stays
		unsigned char out[kFixLen] = {};
		bool w = ChooseFix(kRightRun, out);
		Check("the right run: no write, state right", !w && ClassifyFix(kRightRun) == kFixRight &&
			SameBytes(out, kRightRun, kFixLen));
	}
	{   // the engine's own bytes stay
		const unsigned char eng[kFixLen] = {0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x08, 0x89, 0x4D, 0xFC, 0x8B, 0x45};
		unsigned char out[kFixLen] = {};
		bool w = ChooseFix(eng, out);
		Check("the engine's bytes: no write, state engine", !w && ClassifyFix(eng) == kFixEngine &&
			SameBytes(out, eng, kFixLen));
	}
	{   // a run that differs from 9.70's in one byte stays, in every position
		bool all = true;
		for (int i = 0; i < kFixLen; i++) {
			unsigned char odd[kFixLen];
			for (int j = 0; j < kFixLen; j++) odd[j] = kStewieRun[j];
			odd[i] ^= 0x01;
			unsigned char out[kFixLen] = {};
			bool w = ChooseFix(odd, out);
			if (w || ClassifyFix(odd) != kFixOther || !SameBytes(out, odd, kFixLen)) all = false;
		}
		Check("one byte off 9.70's run, any position: no write, state other", all);
	}
	{   // the end word
		Check("end: key 0", std::string(FixEndWord(false, false, kFixStewie)) == "off");
		Check("end: written, right stands", std::string(FixEndWord(true, true, kFixRight)) == "written");
		Check("end: no write, engine", std::string(FixEndWord(true, false, kFixEngine)) == "not needed");
		Check("end: no write, right", std::string(FixEndWord(true, false, kFixRight)) == "not needed");
		Check("end: written, then 9.70's run back", std::string(FixEndWord(true, true, kFixStewie)) == "other");
		Check("end: no write, other", std::string(FixEndWord(true, false, kFixOther)) == "other");
		Check("state names", std::string(FixStateName(kFixStewie)) == "stewie" &&
			std::string(FixStateName(kFixRight)) == "right" && std::string(FixStateName(kFixEngine)) == "engine" &&
			std::string(FixStateName(kFixOther)) == "other");
	}
	std::printf(g_fail ? "%d FAILED\n" : "all passed\n", g_fail);
	return g_fail ? 1 : 0;
}
