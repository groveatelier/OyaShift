# 七式 四型 キーレイアウト図  (Layout 16)
--- 

## 一般

| 段 | 列1 | 2 | 3 | 4 | 5 | 6 |\||7 | 8 | 9 | 10 | 11 | 12 | 
|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| 3 | ESC | Q ぁ<br/>？ 。| W え<br/>　か | E り<br/>　た | R ゃ<br/>　こ | T れ<br/>　さ | \|| Y よ<br/>ぱ ら | U に<br/>　ち | I る<br/>　く | O ま<br/>　つ | P ぇ<br/>ぴ　、 | ¥ \|<br/> |
| 2 | TAB | A を<br/>　う | S あ<br/>　し | D な<br/>　て | F ゅ<br/>　け | G も<br/>　せ | \|| H み<br/>　は | J お<br/>　と | K の<br/>　き | L ょ<br/>ぽ い | ; : っ<br/>＜ ん | ENTER | 
| 1 | MLB/Sft  | Z ぅ<br/>　。| X ー<br/>　ひ | C ろ<br/>　す | V や<br/>　ふ | B ぃ<br/>　へ | \|| N ぬ<br/>ぷ め | M ゆ<br/>　そ | , < む<br/>ぺ ね | . > わ<br/> ほ | / ? ぉ<br/>＞ ・ | Sft |
| 0 |  | | Meta | B.Bk | Spc/<br/>FnB | sft | \|| sft | FnA | B.Fd | FnC |  |  |
| -1 |  | |  |  |  | Spc | \|| Spc/Sft3 | | | | | |

## FnA : 移動 ＆ 記号 / FnB : 数字＆記号
| 段 | 列1 | 2 | 3 | 4 | 5 | 6 |\||7 | 8 | 9 | 10 | 11 | 12 | 
|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| 3A<br/> | ESC<br/>Ctl+Z | ( | ) | # | [ {| ] } | \|| Sel1<br/>*| Home<br/>7 ' | Ins<br/>8 ( | PgUp<br/>9 ) | *BS2T<br/>-- | BS 1L<br/>-- |
| 2A<br/>2B | Indnt/Ctl<br/>Ctl | ` ~ | ^ % | & * | + - | ' " | \|| DUP<br/>- + | End<br/>4 $ | Up<br/>5 % | PgDn<br/>6 & | *DEL2E<br/>; :| DEL 1L<br/>Sft+Enter |
| 1A<br/>1B | Alt<br/>sft0 | \\ _ | @ ` | ! | _ | = | \|| <br/>0 = | Left<br/>1 ! | Down<br/>2 " | Right<br/>3 # | <br/>/ ? | Ctl<br/>Alt |
| 0A<br/>0B |  | | <br/>Caps |  | sft0<br/>_FnB_ | sft | \|| sft | _FnA_<br/>sft0 |  | NumLk<br/>. , |  |  |
| -1 |  | |  |  |  | sft0<br/>Spc | \|| Spc<br/>sft0 | | | | | |
* ＊親シフトと同時押し要

## Sft3 : 数字＆FnKey / FnC : Special
| 段 | 列1 | 2 | 3 | 4 | 5 | 6 |\||7 | 8 | 9 | 10 | 11 | 12 | 
|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| 3S<br/>3C | ESC<br/>REIPL | F1<br/>全角 | F2<br/>かな | F3<br/>ひら | F4<br/>カタ | F10<br/>無変換 | \|| *<br/>-- | 7 '<br/>-- | 8 (<br/>App1 | 9 )<br/>BriUP | <br/>-- | <br/>Reload |
| 2S<br/>2C | Sft+Tab/<br/>PrntSc | F5<br/>AnaCal | F6<br/>-- | F7<br/>--| F8<br/>-- | F9<br/>変換 | \|| - +<br/>-- | 4 $<br/>-- | 5  %<br/>App2 | 6 &<br/>BriDN | <br/>-- | Sft+Enter<br/>-- |
| 1S<br/>1C | Ctl<br/>P.Brk | F11<br/>CtAl+DEL | F12<br/>-- | <br/>Ctl+AC | <br/>-- | <br/>Ctl+Brk | \|| 0<br/>-- | 1 !<br/>-- | 2 "<br/>Mute | 3 #<br/>-- | / ?<br/>-- | Alt<br/>ScrLk |
| 0S<br/>0C |  |  | <br/>IMESW |  | Spc<br/>-- | Shift<br/>-- | \|| Shift<br/>-- | | | <br/>_FnC_ |  | |
| -1 |  | |  |  |  | Spc | \|| _Sft3_ | | | | | |


---

# 次への検討課題
- HoldTap moduleを止めて自前のモジュールを作成する。  
- 親指シフトまわりの処理をモジュール化する。もしくはリファクタリングする。
- エージェントキーの検索を高速化する。

