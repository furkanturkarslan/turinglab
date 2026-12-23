import pytest
import os
from turinglab.tm_engine import SingleTapeTM

# Makine YAML dosyalarının bulunduğu dizini ayarla
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MACHINES_DIR = os.path.join(BASE_DIR, "machines")

def get_tm(filename):
    return SingleTapeTM.from_yaml(os.path.join(MACHINES_DIR, filename))

# --- TM-1: Unary to Binary Testleri ---
def test_unary_to_binary():
    tm = get_tm("unary_to_binary.yaml")
    # 2 Kabul (Accept)
    assert tm.run("111").accepted == True
    assert tm.run("1").accepted == True
    # 2 Ret (Reject)
    assert tm.run("101").accepted == False  # Geçersiz alfabe
    assert tm.run("0").accepted == False    # Girdi sadece 1 olmalı
    # 1 Kenar Durum (Boş string)
    assert tm.run("").accepted == True

# --- TM-2: Binary Compare Testleri ---
def test_binary_compare():
    tm = get_tm("binary_compare.yaml")
    # 2 Kabul (İlk sayı > İkinci sayı)
    assert tm.run("11#10").accepted == True
    assert tm.run("100#011").accepted == True
    # 2 Ret (İlk sayı <= İkinci sayı)
    assert tm.run("10#10").accepted == False # Eşit
    assert tm.run("01#11").accepted == False # Küçük
    # 1 Kenar Durum (Sadece ayraç)
    assert tm.run("#").accepted == False

# --- TM-3: String Copy Testleri ---
def test_string_copy():
    tm = get_tm("string_copy.yaml")
    # 2 Kabul
    res1 = tm.run("abba")
    assert res1.accepted == True
    assert "abba#abba" in res1.final_tape.replace("B", "")
    res2 = tm.run("a")
    assert res2.accepted == True
    assert "a#a" in res2.final_tape.replace("B", "")
    # 2 Ret
    assert tm.run("abc").accepted == False # Yabancı karakter
    assert tm.run("a#b").accepted == False # Zaten kopyalanmış format
    # 1 Kenar Durum
    res_edge = tm.run("")
    assert res_edge.accepted == True
    assert "#" in res_edge.final_tape.replace("B", "")

# --- TM-4: Parantez Kontrolü Testleri ---
def test_parentheses_checker():
    tm = get_tm("balanced_parentheses.yaml")
    # 2 Kabul (Dengeli)
    assert tm.run("(()())").accepted == True
    assert tm.run("(())").accepted == True
    # 2 Ret (Dengesiz)
    assert tm.run("(()").accepted == False
    assert tm.run(")(").accepted == False
    # 1 Kenar Durum (Boşluk da teknik olarak dengelidir)
    assert tm.run("").accepted == True