const std = @import("std");

fn createTable(key: []const u8) [256]u8 {
    @setEvalBranchQuota(50_000); // increase eval branch quote for the evil function :)

    var table: [256]u8 = undefined;

    var power: u8 = 0;
    for (key) |c| power +%= c;
    power &= 0xf;

    inline for (0..256) |i| table[i] = i;

    inline for (0..256) |i| {
        const sum = key[i % key.len] +% i;
        const mod = (sum *% 7) % 256;
        const raw_number: f64 = std.math.pow(f64, @floatFromInt(sum), @floatFromInt(power));
        const number: f64 = std.math.mod(f64, @floatFromInt(mod), raw_number) catch unreachable;

        const j: usize = @intFromFloat(number);
        std.mem.swap(u8, &table[i], &table[j]);
    }
    return table;
}

fn bufEncrypt(table: [256]u8, content: []const u8, buf: []u8) []u8 {
    for (0.., content) |i, c|
        buf[i] = table[table[c]];

    return buf[0..content.len];
}

pub fn main() !void {
    const key = "!i!i!i!p0w3rFu1z1g!i!i!i!";

    const encrypted_answer = comptime blk: {
        const table = createTable(key);
        const raw = "flag{aN@ly21n9_c0mp1Ex_c0d3_i5_h@3d_bU7_d3bUgI7g_Is_Ez!}";

        var buf: [raw.len]u8 = undefined;
        _ = bufEncrypt(table, raw, &buf);

        const final = buf;
        break :blk &final;
    };
    const table = createTable(key);

    const stdout = std.io.getStdOut();

    const stdin = std.io.getStdIn();
    const reader = stdin.reader();

    var input_buf: [64]u8 = undefined;
    var fbs = std.io.fixedBufferStream(&input_buf);
    const fbs_writer = fbs.writer();

    try stdout.writeAll("maybe it's a zig-zag way to find the answer, but believe that you will be able to find some simple ways!! (xd\n");
    try stdout.writeAll("type your answer: ");
    try reader.streamUntilDelimiter(fbs_writer, '\n', null);

    const input = fbs.getWritten();
    const trimmed_input = std.mem.trimRight(u8, input, "\r");

    var encrypt_buf: [64]u8 = undefined;
    const encrypted_input = bufEncrypt(table, trimmed_input, &encrypt_buf);

    if (std.mem.eql(u8, encrypted_answer, encrypted_input)) {
        try stdout.writeAll("right!!!\n");
    } else {
        try stdout.writeAll("wrong. xwx\n");
    }
}
