# 七式（Nana-Shiki） 四型回路
## Key 結線 について

七式のKey 結線マトリックスを考える。  
ラッピング工具で結線していくので、作業の容易性を優先させる。  
ダイオードは総のマトリックスキーに挿入する。

| Rows\\Columns  | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| 0 | ESC  | w    | r    | y    | i    | p    | (NC) |  
| 1 | Tab  | s    | f    | h    | k    | ;    | (NC) |  
| 2 | LShift | x  | v    | n    | ,    | /    | (NC) |  
| 3 | Caps | meta | LFnA | ROya | M-Btn | RAlt | L-Spc | 
| 4 | LAlt | TBD  | LOya | RFnA | RFnC | NumL | R-Spc | 
| 5 | z    | c    | b    | m    | .    | RShift | L-Btn | 
| 6 | a    | d    | g    | j    | l    | Enter | R-Btn |
| 7 | q    | e    | t    | u    | o    | BS | D-Btn |

---

## LED 結線 (YD-RP2040 搭載LED)

| pin# | 接続先 | 備考 |
|:---:|:---:|:---:|
| GPIO25 | 青色LED | microcontroller* include要 |
| GP23 | RGB LED | kmk.extensions.RGB* |

---

## アナログステック

| pin# | 接続先 | 備考 |
|:---:|:---:|:---:|
| GP26 | x軸 | analogio |
| GP27 | y軸 | analogio |
| 3.3V | High | |
| GND | Low | ||

---

## ホイール

| pin# | 接続先 | 備考 |
|:---:|:---:|:---:|
| GP19 | a相 | 1 pin |
| GP18 | b相 | 2 pin |
| GND | 共通 | 3 pin |

---

## 独立スイッチ

SW ONでホイール及びポインターの速度アップ

| pin# | 接続先 | 備考 |
|:---:|:---:|:---:|
| GP16 | ホイールブースト/ストレージブート | 内部プルアップ |
| GP15 | OS切り替え | 内部プルアップ |

---

