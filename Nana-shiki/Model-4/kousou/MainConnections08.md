# 七式（Nana-Shiki） 四型回路
## Key 結線 について

七式のKey 結線マトリックスを考える。  
ラッピング工具で結線していくので、作業の容易性を優先させる。  
ダイオードは総のマトリックスキーに挿入する。

| Rows\\Columns  | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| 0 | ESC  | w    | r    | y    | i    | p    | (NC) |  
| 1 | Tab  | s    | f    | h    | k    | ;    | (NC) |  
| 2 | LAlt | x    | v    | n    | ,    | /    | M-Btn |  
| 3 | -NC- | meta | LFnA | ROya | TBD  | -NC- | L-Spc | 
| 4 | -NC- | TBD  | LOya | RFnA | RFnC | -NC- | R-Spc | 
| 5 | z    | c    | b    | m    | .    | RAlt | L-Btn | 
| 6 | a    | d    | g    | j    | l    | Enter | R-Btn |
| 7 | q    | e    | t    | u    | o    | BS   | D-Btn |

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
| GP15 | ホイールブースト/ストレージブート | 内部プルアップ |
| GP16 | OS切り替え | 内部プルアップ |

---

