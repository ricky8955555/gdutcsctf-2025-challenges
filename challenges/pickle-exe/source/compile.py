# type: ignore

import argparse
import base64
import pickle
import pickletools
from random import Random
from string import Template


CODE_TEMPLATE = Template(
    """
import base64
import pickle

def dummy_function(*args):
    pass

if __name__ == "__main__":
    bytecode = base64.b64decode("$encoded_bytecode")
    pickle.loads(bytecode)
    """.strip()
)


def dummy_function(*args):
    pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-code", default=None)
    parser.add_argument("--output-bytecode", default=None)
    parser.add_argument("--disassemble", action="store_true", default=False)
    parser.add_argument("--run", action="store_true", default=False)

    args = parser.parse_args()

    # fmt: off
    make_reduce_type = \
        lambda func, args: \
            type(
                f"ReduceObj_{func.__qualname__}_{args}",
                (object,),
                {"__reduce__": lambda self: (func, args)},
            )

    wrap_function = \
        lambda func: \
            lambda *args: \
                make_reduce_type(func, args)()
    
    make_procedure = \
        lambda *args: \
            make_reduce_type(dummy_function, tuple(
                make_reduce_type(dummy_function, (arg,))()
                for arg in args
            ))()
    # fmt: on

    new_random = make_reduce_type(Random, ())
    random_seed = wrap_function(Random.seed)
    random_randint = wrap_function(Random.randint)

    new_bytearray = make_reduce_type(bytearray, ())
    bytearray_append = wrap_function(bytearray.append)

    input_function = wrap_function(input)
    print_function = wrap_function(print)

    new_str = wrap_function(str)
    str_add = wrap_function(str.__add__)
    str_strip = wrap_function(str.strip)
    str_equal = wrap_function(str.__eq__)
    str_startswith = wrap_function(str.startswith)
    str_endswith = wrap_function(str.endswith)
    str_removeprefix = wrap_function(str.removeprefix)
    str_removesuffix = wrap_function(str.removesuffix)

    bool_and = wrap_function(bool.__and__)
    bool_or = wrap_function(bool.__or__)

    int_xor = wrap_function(int.__xor__)

    new_bytes = wrap_function(bytes)
    bytes_decode = wrap_function(bytes.decode)
    bytes_hex = wrap_function(bytes.hex)

    xor_value = 0o114
    raw_flag_part1 = b"p1cKl3_i5_s0o0o_p0w3rrrfU111_"
    xored_flag_part1 = bytes(c ^ xor_value for c in raw_flag_part1)

    flag_part1_byte_list = [int_xor(c, xor_value) for c in xored_flag_part1]
    flag_part1_bytes = new_bytes(flag_part1_byte_list)
    flag_part1 = bytes_decode(flag_part1_bytes, "ascii")

    rand = new_random()

    flag_part2_byte_list = [random_randint(rand, 0, 0xFF) for _ in range(8)]
    flag_part2_bytes = new_bytes(flag_part2_byte_list)
    flag_part2 = bytes_hex(flag_part2_bytes)

    flag_content = str_add(flag_part1, flag_part2)
    flag = str_add(str_add("flag{", flag_content), "}")

    user_input = input_function("answer: ")
    stripped_input = str_strip(user_input)

    correct = str_equal(stripped_input, flag)

    procedure = make_procedure(
        random_seed(rand, 0x0D000721),
        print_function("is correct:", correct),
    )

    bytecode = pickle.dumps(procedure, protocol=0)

    encoded_bytecode = base64.b64encode(bytecode).decode("ascii")
    code = CODE_TEMPLATE.substitute({"encoded_bytecode": encoded_bytecode})

    if args.output_code:
        with open(args.output_code, "w", encoding="latin1") as fp:
            fp.write(code)

    if args.output_bytecode:
        with open(args.output_bytecode, "wb") as fp:
            fp.write(bytecode)

    if args.disassemble:
        pickletools.dis(bytecode)

    if args.run:
        exec(code)
