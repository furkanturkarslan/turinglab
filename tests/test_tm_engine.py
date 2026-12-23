import pytest
import os
from turinglab.tm_engine import SingleTapeTM, RunResult

# Testler için bellekte geçici bir YAML dosyası oluşturan fixture
@pytest.fixture
def valid_yaml_path(tmp_path):
    content = """
    name: "binary_increment"
    states: [q0, q_back, q_done, q_accept]
    input_alphabet: ["0", "1"]
    tape_alphabet: ["0", "1", "B"]
    blank: "B"
    start_state: q0
    accept_states: [q_accept]
    reject_states: []
    transitions:
      - state: q0
        read: "0"
        next: q0
        write: "0"
        move: R
      - state: q0
        read: "1"
        next: q0
        write: "1"
        move: R
      - state: q0
        read: "B"
        next: q_back
        write: "B"
        move: L
      - state: q_back
        read: "0"
        next: q_done
        write: "1"
        move: L
      - state: q_back
        read: "1"
        next: q_back
        write: "0"
        move: L
      - state: q_done
        read: "0"
        next: q_done
        write: "0"
        move: L
      - state: q_done
        read: "1"
        next: q_done
        write: "1"
        move: L
      - state: q_done
        read: "B"
        next: q_accept
        write: "B"
        move: R
    """
    p = tmp_path / "test_tm.yaml"
    p.write_text(content, encoding="utf-8")
    return str(p)

# TEST 1: Geçerli bir YAML dosyası hatasız yüklenmeli
def test_load_valid_yaml(valid_yaml_path):
    tm = SingleTapeTM.from_yaml(valid_yaml_path)
    assert tm.name == "binary_increment"
    assert tm.start_state == "q0"

# TEST 2: Hatalı veya eksik YAML dosyası ValueError fırlatmalı
def test_invalid_yaml(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("name: bad\nstates: []", encoding="utf-8")
    with pytest.raises(ValueError):
        SingleTapeTM.from_yaml(str(p))

# TEST 3: Geçerli girdi ile makine doğru sonucu (1100) üretip kabul etmeli
def test_binary_increment_accept(valid_yaml_path):
    tm = SingleTapeTM.from_yaml(valid_yaml_path)
    res = tm.run("1011")
    assert res.accepted is True
    assert res.final_tape.replace("B", "") == "1100"

# TEST 4: Kural olmayan bir sembol geldiğinde 'no_transition' ile reddetmeli
def test_no_transition(valid_yaml_path):
    tm = SingleTapeTM.from_yaml(valid_yaml_path)
    res = tm.run("X") # X alfabede yok
    assert res.accepted is False
    assert res.reason == "no_transition"

# TEST 5: Maksimum adım sayısını aştığında 'timeout' vermeli
def test_timeout(valid_yaml_path):
    tm = SingleTapeTM.from_yaml(valid_yaml_path)
    res = tm.run("1011", max_steps=2) # Bilerek 2 adımda kesiyoruz
    assert res.accepted is False
    assert res.reason == "timeout"

# TEST 6: Verbose modu açıkken standart çıktıya köşeli parantezli log basmalı
def test_verbose_output(valid_yaml_path, capsys):
    tm = SingleTapeTM.from_yaml(valid_yaml_path)
    tm.run("0", max_steps=2, verbose=True)
    captured = capsys.readouterr()
    assert "Durum:" in captured.out
    assert "Hareket:" in captured.out
    assert "[" in captured.out and "]" in captured.out

# TEST 7: Makine her adımı history listesine sırasıyla kaydetmeli
def test_history_length(valid_yaml_path):
    tm = SingleTapeTM.from_yaml(valid_yaml_path)
    res = tm.run("0")
    assert len(res.history) > 0
    assert res.history[0].state == "q0"

# TEST 8: Şerit tamamen boş olduğunda da çökmeden çalışmalı
def test_empty_input(valid_yaml_path):
    tm = SingleTapeTM.from_yaml(valid_yaml_path)
    res = tm.run("")
    assert isinstance(res.steps, int)