/* A 3-process LIFO swapper. Classroom exercise.
 * Build: cc pop_sol_c.c -o pop_sol_c
 */
#include <stdio.h>
#include <string.h>
#include <stdint.h>

#define NPROC 3
#define NSWP  2
#define IMAGE_SIZE 256

struct proc {
    int pid;
    int slot;
    int state; /* 0 free, 1 ready, 2 running */
    int parent;
};

static struct proc procs[NPROC];
static uint8_t swap_slots[NSWP][IMAGE_SIZE];
static int     slot_owner[NSWP] = {-1, -1};
static int     cpid = 0;

static int find_slot(int pid) {
    for (int i = 0; i < NSWP; ++i)
        if (slot_owner[i] == pid) return i;
    return -1;
}

static int sol_push(int pid, const uint8_t *img, size_t n) {
    if (n > IMAGE_SIZE) return -1;
    int s = find_slot(pid);
    if (s < 0) {
        for (int i = 0; i < NSWP; ++i)
            if (slot_owner[i] == -1) { s = i; break; }
        if (s < 0) return -1;
        slot_owner[s] = pid;
    }
    memcpy(swap_slots[s], img, n);
    return s;
}

static int sol_pop(int pid, uint8_t *out, size_t n) {
    int s = find_slot(pid);
    if (s < 0 || n > IMAGE_SIZE) return -1;
    memcpy(out, swap_slots[s], n);
    return 0;
}

int main(void) {
    for (int i = 0; i < NPROC; ++i)
        procs[i] = (struct proc){i, i, i == 0 ? 1 : 0, -1};

    printf("initial: cpid=%d, procs=%d\n", cpid, NPROC);

    /* fork: push parent, child runs */
    uint8_t img[IMAGE_SIZE];
    memset(img, 0xAA, sizeof(img));
    if (sol_push(cpid, img, sizeof(img)) < 0) {
        printf("fork failed: no swap slot\n");
        return 1;
    }
    cpid++;
    printf("after fork: cpid=%d, slot_of_parent=%d\n",
           cpid, find_slot(cpid - 1));

    /* exit: pop parent */
    uint8_t out[IMAGE_SIZE];
    if (sol_pop(cpid - 1, out, sizeof(out)) < 0) {
        printf("exit failed: no parent image\n");
        return 1;
    }
    cpid--;
    printf("after exit: cpid=%d, restored_first_byte=0x%02x\n",
           cpid, out[0]);
    return 0;
}
