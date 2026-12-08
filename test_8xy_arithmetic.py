
from chip8.machine import Machine
from chip8.cpu import CPU


def run_instruction(opcode, vx, vy):
    machine = Machine()
    cpu = CPU(machine)

    x = (opcode >> 8) & 0xF
    y = (opcode >> 4) & 0xF

    machine.V[x] = vx
    machine.V[y] = vy

    cpu.execute(opcode)

    return machine.V[x], machine.V[0xF]


def test_8xy0_set():
    result, _ = run_instruction(0x8120, 10, 25)
    assert result == 25


def test_8xy1_or():
    result, _ = run_instruction(0x8121, 0b1010, 0b1100)
    assert result == 0b1110


def test_8xy2_and():
    result, _ = run_instruction(0x8122, 0b1010, 0b1100)
    assert result == 0b1000


def test_8xy3_xor():
    result, _ = run_instruction(0x8123, 0b1010, 0b1100)
    assert result == 0b0110


def test_8xy4_add_without_carry():
    result, flag = run_instruction(0x8124, 10, 20)
    assert result == 30
    assert flag == 0


def test_8xy4_add_with_carry():
    result, flag = run_instruction(0x8124, 200, 100)
    assert result == 44
    assert flag == 1


def test_8xy5_subtract_without_borrow():
    result, flag = run_instruction(0x8125, 20, 10)
    assert result == 10
    assert flag == 1


def test_8xy5_subtract_with_borrow():
    result, flag = run_instruction(0x8125, 10, 20)
    assert result == 246
    assert flag == 0


def test_8xy6_shift_right():
    # Brief: VX = VY shifted right, so the value goes in VY
    result, flag = run_instruction(0x8126, 0, 0b00000101)
    assert result == 0b00000010
    assert flag == 1


def test_8xy7_reverse_subtract_without_borrow():
    result, flag = run_instruction(0x8127, 10, 20)
    assert result == 10
    assert flag == 1


def test_8xy7_reverse_subtract_with_borrow():
    result, flag = run_instruction(0x8127, 20, 10)
    assert result == 246
    assert flag == 0


def test_8xye_shift_left():
    # Brief: VX = VY shifted left, so the value goes in VY
    result, flag = run_instruction(0x812E, 0, 0b10000001)
    assert result == 2
    assert flag == 1


if __name__ == "__main__":
    tests = [
        test_8xy0_set,
        test_8xy1_or,
        test_8xy2_and,
        test_8xy3_xor,
        test_8xy4_add_without_carry,
        test_8xy4_add_with_carry,
        test_8xy5_subtract_without_borrow,
        test_8xy5_subtract_with_borrow,
        test_8xy6_shift_right,
        test_8xy7_reverse_subtract_without_borrow,
        test_8xy7_reverse_subtract_with_borrow,
        test_8xye_shift_left,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print(f"\nAll {len(tests)} arithmetic tests passed!")
