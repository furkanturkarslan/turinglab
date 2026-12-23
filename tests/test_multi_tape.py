import os
from turinglab.multi_tape import MultiTapeTM

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MACHINES_DIR = os.path.join(BASE_DIR, "machines")

def test_multi_tape_copy():
    tm = MultiTapeTM.from_yaml(os.path.join(MACHINES_DIR, "multi_tape_copy.yaml"))
    
    # Test 1: Standart binary string
    res1 = tm.run("101")
    assert res1.accepted is True
    assert "101" in res1.final_tapes[1]
    assert "101" in res1.final_tapes[2]

    # Test 2: Sadece 1'ler
    res2 = tm.run("1111")
    assert res2.accepted is True
    assert "1111" in res2.final_tapes[1]

    # Test 3: Sadece 0'lar
    res3 = tm.run("00")
    assert res3.accepted is True
    assert "00" in res3.final_tapes[2]

    # Test 4: Tek karakter
    res4 = tm.run("1")
    assert res4.accepted is True
    assert "1" in res4.final_tapes[1]

    # Test 5: Boş girdi (Kenar durum)
    res5 = tm.run("")
    assert res5.accepted is True
    assert res5.final_tapes[1].replace("B", "") == ""