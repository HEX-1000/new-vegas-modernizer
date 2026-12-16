// MUAnimList's rule for the passes, second form (docs/modern-into-needs-on.md, D28 and Part 1m item 3), and the
// choice of the fix, third form (D29, Part 1n item 2). Pure code with no engine and no Windows header, so
// plugin\test\test_animlist.cpp can test it on the host.
//
// A reading is every entry of the store with its total (the paths of its 12 slots). `best` of an entry is its
// highest total in any reading of the session, the reading as found included. A pass is whole when every entry's
// total equals its `best`. The cure ends at the first whole pass in which every entry's `best` has been read at
// least twice. At maxPasses it ends anyway ("gave up"), and the entries below their `best` or whose `best` was read
// once are named. An entry that the book knows and a reading lacks counts as not whole in that reading.
#pragma once

#include <map>
#include <string>
#include <utility>
#include <vector>

namespace animlist {

enum Next { kGoOn = 0, kDone = 1, kGaveUp = 2 };

typedef std::vector<std::pair<std::string, int> > Reading;   // key, total (-1: unreadable)

struct Mark {
	int best = -1;     // the highest total read in the session
	int atBest = 0;    // how many readings gave that total
};

class Book {
public:
	// One reading of every entry, in any moment of the session (init, the main menu, a pass, a load).
	void Read(const Reading& r) {
		for (const auto& e : r) {
			Mark& m = marks_[e.first];
			if (e.second > m.best) {
				m.best = e.second;
				m.atBest = 1;
			} else if (e.second == m.best) {
				m.atBest++;
			}
		}
	}

	// Whether the reading is whole by the rule: every entry the book knows is in it at its best, read twice.
	bool Whole(const Reading& r) const { return NotWhole(r).empty(); }

	// The keys that keep the reading from being whole, in the book's order.
	std::vector<std::string> NotWhole(const Reading& r) const {
		std::map<std::string, int> got(r.begin(), r.end());
		std::vector<std::string> out;
		for (const auto& kv : marks_) {
			auto it = got.find(kv.first);
			if (it == got.end() || it->second < kv.second.best || kv.second.atBest < 2) out.push_back(kv.first);
		}
		return out;
	}

	// The reading after pass `pass` (1 for the first call of the cure): recorded, then judged.
	Next AfterPass(const Reading& r, int pass, int maxPasses) {
		if (maxPasses < 1) maxPasses = 1;
		Read(r);
		if (Whole(r)) return kDone;
		return pass >= maxPasses ? kGaveUp : kGoOn;
	}

	bool Known(const std::string& key) const { return marks_.count(key) != 0; }
	int Best(const std::string& key) const {
		auto it = marks_.find(key);
		return it == marks_.end() ? -1 : it->second.best;
	}
	int AtBest(const std::string& key) const {
		auto it = marks_.find(key);
		return it == marks_.end() ? 0 : it->second.atBest;
	}
	size_t Size() const { return marks_.size(); }

private:
	std::map<std::string, Mark> marks_;
};

inline const char* NextName(Next v) {
	return v == kDone ? "done" : v == kGaveUp ? "gave up" : "go on";
}

// ---- The fix of D29 (Part 1n item 2): the empty test of the engine's list type at 0x8256D0.
// 9.70's run is what Stewie's Tweaks 9.70 writes there (`xorps xmm0,xmm0; comisd xmm0,[ecx]; sete al; ret`: item
// and next read as one double, so a head whose next pointer makes a NaN reads as empty, fact 74 d). The right run is
// the test `item | next == 0` (`mov eax,[ecx+4]; or eax,[ecx]; sete al; ret`, two int3 to fill the 11 bytes), the
// run the `lab` image held. The engine's own function starts with kEngineHead.
const int kFixLen = 11;
const unsigned char kStewieRun[kFixLen] = {0x0F, 0x57, 0xC0, 0x66, 0x0F, 0x2F, 0x01, 0x0F, 0x94, 0xC0, 0xC3};
const unsigned char kRightRun[kFixLen] = {0x8B, 0x41, 0x04, 0x0B, 0x01, 0x0F, 0x94, 0xC0, 0xC3, 0xCC, 0xCC};
const unsigned char kEngineHead[8] = {0x55, 0x8B, 0xEC, 0x83, 0xEC, 0x08, 0x89, 0x4D};

enum FixState { kFixStewie = 0, kFixRight = 1, kFixEngine = 2, kFixOther = 3 };

inline bool SameBytes(const unsigned char* a, const unsigned char* b, int n) {
	for (int i = 0; i < n; i++)
		if (a[i] != b[i]) return false;
	return true;
}

inline FixState ClassifyFix(const unsigned char found[kFixLen]) {
	if (SameBytes(found, kStewieRun, kFixLen)) return kFixStewie;
	if (SameBytes(found, kRightRun, kFixLen)) return kFixRight;
	if (SameBytes(found, kEngineHead, 8)) return kFixEngine;
	return kFixOther;
}

inline const char* FixStateName(FixState s) {
	return s == kFixStewie ? "stewie" : s == kFixRight ? "right" : s == kFixEngine ? "engine" : "other";
}

// The choice over a buffer: true, with the right run in out, only when found is 9.70's run; otherwise false and out
// holds found unchanged (nothing is written over bytes that are not 9.70's run).
inline bool ChooseFix(const unsigned char found[kFixLen], unsigned char out[kFixLen]) {
	bool write = ClassifyFix(found) == kFixStewie;
	for (int i = 0; i < kFixLen; i++) out[i] = write ? kRightRun[i] : found[i];
	return write;
}

// The word of `fix end` at the main menu: key 0 "off"; a write made and the right run stands "written"; no write and
// the right run or the engine's bytes stand "not needed"; anything else "other".
inline const char* FixEndWord(bool keyOn, bool written, FixState now) {
	if (!keyOn) return "off";
	if (written && now == kFixRight) return "written";
	if (!written && (now == kFixRight || now == kFixEngine)) return "not needed";
	return "other";
}

}  // namespace animlist
