// The stub test's host: the fake game image and nothing else. The test itself is test_stub_body.dll (test_stub.cpp).
//
// Since version 30. Until version 29 the test was one exe: its own code and constants lay at 0x00401000 and up, and the
// fake image (a static array) had to start under 0x00435DD0, the lowest game address the plugin touched. That left the
// test 1.4 KB of code to grow (the build went to /MD in version 16 and to /O1 in version 27 for it), and version 30
// calls a game function at 0x00410220, which lay inside the test's own code. With the test's code in a DLL, this exe
// holds a few hundred bytes of start-up code, and the array starts a few pages above 0x00401000. The exe is linked at
// the game's base, fixed (plugin\build.cmd).
extern "C" __declspec(dllimport) int RunStubTest(char* image, unsigned size);

static char g_image[0x00F00000];   // the test checks that it covers every game address the plugin touches

int main() {
	return RunStubTest(g_image, sizeof(g_image));
}
