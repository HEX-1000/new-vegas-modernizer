/* The check of tools/fnv_watch.py outside the game (docs/feature-plan.md, F7, "The load crash, to catch").

   watch_target.exe <n> <wait ms> [av]

   A 32-bit program built with the plugin's toolchain. It puts a heap block with the first dword 0102F55C (a plain
   reference's vtable) and prints "pid <pid> addr <hex> value <hex>". Thread A, made at the start (before a watch
   attaches), waits <wait ms> and lowers the dword <n> times, 100 ms apart. Then the main thread raises and catches
   an exception of its own (a watch must pass it back), makes thread B (made after the attach), which lowers the
   dword once more, and prints the value. With "av" it then calls heap memory with no execute right (eip outside
   every module, as in the 2026-12-06 crashes) inside __try and prints the code its own handler caught.
   Expected with a watch: n + 1 hits with eip in watch_target.exe, `value changed` at the first; with "av" a fault
   record, the detach, and the program's own handler still catching the fault. The output is the same with and
   without the watch, apart from the pid and the address. */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static volatile DWORD *g_obj;
static int g_n, g_wait;

static DWORD WINAPI lower_n(LPVOID unused)
{
    int i;
    (void)unused;
    Sleep(g_wait);
    for (i = 0; i < g_n; i++) {
        g_obj[0] -= 1;
        Sleep(100);
    }
    return 0;
}

static DWORD WINAPI lower_once(LPVOID unused)
{
    (void)unused;
    g_obj[0] -= 1;
    return 0;
}

int main(int argc, char **argv)
{
    HANDLE a, b;
    int av = argc > 3 && strcmp(argv[3], "av") == 0;
    g_n = argc > 1 ? atoi(argv[1]) : 5;
    g_wait = argc > 2 ? atoi(argv[2]) : 5000;
    g_obj = (volatile DWORD *)HeapAlloc(GetProcessHeap(), HEAP_ZERO_MEMORY, 0x100);
    g_obj[0] = 0x0102F55C;
    printf("pid %lu addr %08X value %08X\n", GetCurrentProcessId(), (unsigned)(UINT_PTR)g_obj, (unsigned)g_obj[0]);
    fflush(stdout);

    a = CreateThread(NULL, 0, lower_n, NULL, 0, NULL);
    WaitForSingleObject(a, INFINITE);
    CloseHandle(a);
    printf("after thread A: %08X\n", (unsigned)g_obj[0]);

    __try {
        RaiseException(0xE0001234, 0, 0, NULL);
        printf("own exception not raised\n");
    } __except (GetExceptionCode() == 0xE0001234 ? EXCEPTION_EXECUTE_HANDLER : EXCEPTION_CONTINUE_SEARCH) {
        printf("own exception caught\n");
    }

    b = CreateThread(NULL, 0, lower_once, NULL, 0, NULL);
    WaitForSingleObject(b, INFINITE);
    CloseHandle(b);
    printf("after thread B: %08X\n", (unsigned)g_obj[0]);
    fflush(stdout);

    if (av) {
        unsigned char *code = (unsigned char *)VirtualAlloc(NULL, 4096, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
        code[0] = 0x6A; code[1] = 0x31; code[2] = 0xC3;   /* push 0x31; ret */
        __try {
            ((void (*)(void))code)();
            printf("heap code ran\n");
        } __except (EXCEPTION_EXECUTE_HANDLER) {
            printf("heap code fault caught by the program: %08X\n", (unsigned)GetExceptionCode());
        }
    }
    printf("end\n");
    return 0;
}
