#include <kernel.h>
#include <debug.h>
#include <iopcontrol.h>
#include <loadfile.h>
#include <sbv_patches.h>
#include <sifrpc.h>
#include <stdio.h>
#include <fcntl.h>
#include <string.h>

#define NEWLIB_PORT_AWARE
#include <fileXio_rpc.h>

/* These IRXs are supplied by the PS2SDK toolchain and embedded at build time. */
extern unsigned char iomanX_irx[] __attribute__((aligned(16)));
extern unsigned int size_iomanX_irx;
extern unsigned char fileXio_irx[] __attribute__((aligned(16)));
extern unsigned int size_fileXio_irx;

static void wait_forever(void)
{
    for (;;) {
        SleepThread();
    }
}

static int init_iop_and_filexio(void)
{
    int module_id;

    sceSifInitRpc(0);
    while (!SifIopReset(NULL, 0)) {
    }
    while (!SifIopSync()) {
    }
    sceSifInitRpc(0);

    sbv_patch_enable_lmb();
    sbv_patch_disable_prefix_check();

    module_id = SifExecModuleBuffer(iomanX_irx, size_iomanX_irx, 0, NULL, NULL);
    if (module_id < 0)
        return -1;

    module_id = SifExecModuleBuffer(fileXio_irx, size_fileXio_irx, 0, NULL, NULL);
    if (module_id < 0)
        return -2;

    if (fileXioInit() < 0)
        return -3;

    return 0;
}

int main(void)
{
    static char buffer[256];
    const char *path = "cdrom0:\\VALVE\\HLPS2.TXT;1";
    int fd;
    int bytes_read;
    int init_result;

    init_scr();
    scr_printf("HLPS2 fileXio DVD read test\n");
    scr_printf("Initializing IOP and fileXio...\n");

    init_result = init_iop_and_filexio();
    if (init_result < 0) {
        scr_printf("ERROR: IOP/fileXio init failed (%d)\n", init_result);
        wait_forever();
    }

    scr_printf("Opening: %s\n", path);
    fd = fileXioOpen(path, O_RDONLY);
    if (fd < 0) {
        scr_printf("ERROR: fileXioOpen returned %d\n", fd);
        scr_printf("Check DVD layout: VALVE/HLPS2.TXT\n");
        wait_forever();
    }

    bytes_read = fileXioRead(fd, buffer, (int)sizeof(buffer) - 1);
    fileXioClose(fd);

    if (bytes_read < 0) {
        scr_printf("ERROR: fileXioRead returned %d\n", bytes_read);
        wait_forever();
    }

    buffer[bytes_read] = '\0';
    scr_printf("\nFILE READ OK (%d bytes)\n", bytes_read);
    scr_printf("------------------------------\n");
    scr_printf("%s\n", buffer);
    scr_printf("------------------------------\n");
    scr_printf("DVD file access test complete.\n");

    wait_forever();
    return 0;
}
