#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const unsigned int seed = 0x7a7df1a9;

static const char expected[] = {0xea, 0x5e, 0x17, 0x6f, 0x5f, 0x5c, 0xfe, 0x20,
                                0x6e, 0x43, 0x22, 0x59, 0x89, 0x72, 0xec, 0x7c,
                                0xbb, 0xe8, 0x8c, 0x43, 0xa0, 0x3d, 0x90, 0xc8,
                                0x20, 0x2b, 0xe5, 0x61, 0x36, 0xd7, 0xfe, 0x76,
                                0xfb, 0x56, 0x6c, 0xc1, 0x58, 0xfd, 0x1b};

int main() {
    char   buf[64];
    char   c;
    size_t buflen;
    size_t explen;
    size_t i;

    printf("type your answer: ");

    fgets(buf, sizeof(buf), stdin);
    buf[strcspn(buf, "\r\n")] = 0;

    buflen = strlen(buf);
    explen = sizeof(expected) / sizeof(char);

    if (buflen != explen) {
        puts("incorrect.");
        return 1;
    }

    srand(seed);

    for (i = 0; i < buflen; i++) {
        c = buf[i] ^ rand();

        if (c != expected[i]) {
            puts("incorrect.");
            return 1;
        }
    }

    puts("correct.");
    return 0;
}
