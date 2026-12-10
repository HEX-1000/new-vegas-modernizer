// Release check (docs/release-plan.md, step 2): reads NVCombat_F10.txt and NVCombat_Rivals.txt with the plugin's own
// parsers (f10::ParseTable, rival::ParseTable) on the host, every plugin counted as loaded, and prints what each parse
// met. Built and run by tools/make_release.py.
//   release_tables.exe <F10 table> <rivals table>
// Exit code 0 when both tables parse with 0 lines not understood.
#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "../src/f10_math.h"
#include "../src/rival_math.h"

namespace {

// Every plugin name gets its own load index in the order met, so no row is left out as "not loaded".
struct Names { char name[64][128]; int count = 0; };

int IndexOf(const char* name, void* context) {
	Names& n = *static_cast<Names*>(context);
	for (int i = 0; i < n.count; i++)
		if (!_stricmp(n.name[i], name)) return i;
	if (n.count >= 64) return -1;
	strncpy_s(n.name[n.count], sizeof(n.name[0]), name, _TRUNCATE);
	return n.count++;
}

char* ReadAll(const char* path, size_t& len) {
	FILE* f = nullptr;
	if (fopen_s(&f, path, "rb") || !f) return nullptr;
	fseek(f, 0, SEEK_END);
	long size = ftell(f);
	fseek(f, 0, SEEK_SET);
	char* text = size > 0 ? static_cast<char*>(malloc(size_t(size) + 1)) : nullptr;
	len = text ? fread(text, 1, size_t(size), f) : 0;
	fclose(f);
	if (text) text[len] = 0;
	return text;
}

}  // namespace

int main(int argc, char** argv) {
	if (argc != 3) { printf("usage: release_tables <F10 table> <rivals table>\n"); return 2; }
	int failures = 0;
	{
		size_t len = 0;
		char* text = ReadAll(argv[1], len);
		if (!text) { printf("f10: cannot read %s\n", argv[1]); return 2; }
		Names names;
		f10::Table t;
		bool ok = f10::ParseTable(text, len, IndexOf, &names, t);
		printf("f10: %s: %d kinds, %d bases, %d classes, %d lines, %d not understood, %d of plugins not loaded, %d with "
			"an unknown kind, %d plugins named\n", ok ? "read" : "NOT READ", t.kindCount, t.baseCount, t.classCount,
			t.lines, t.badLines, t.unknownPlugin, t.unknownKind, names.count);
		if (t.badLines) printf("f10: first line not understood: %s\n", t.firstBad);
		if (!ok || t.badLines || t.unknownPlugin || t.unknownKind) failures++;
		f10::FreeTable(t);
		free(text);
	}
	{
		size_t len = 0;
		char* text = ReadAll(argv[2], len);
		if (!text) { printf("rival: cannot read %s\n", argv[2]); return 2; }
		Names names;
		static rival::Table t;   // large: kept off the stack
		bool ok = rival::ParseTable(text, len, IndexOf, &names, t);
		printf("rival: %s: version %d, %d bases, %d bands, %d names, %d weapons, %d lines, %d lines in all, %d not "
			"understood, %d of plugins not loaded, %d plugins named\n", ok ? "read" : "NOT READ", t.version, t.baseCount,
			t.bandCount, t.nameCount, t.weaponCount, t.lineCount, t.total, t.badLines, t.unknownPlugin, names.count);
		if (t.badLines) printf("rival: first line not understood: %s\n", t.firstBad);
		if (!ok || t.badLines || t.unknownPlugin) failures++;
		rival::FreeTable(t);
		free(text);
	}
	printf(failures ? "release_tables: FAILED\n" : "release_tables: both tables read, 0 lines not understood\n");
	return failures ? 1 : 0;
}
