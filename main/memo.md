===============
mysiteに入る cd Django/mysite
仮想環境に入る　python3 -m venv .venv    source .venv/bin/activate
実行する時　python3 manage.py runserver
===============
get(条件)　　　条件を満たすもの　　単数(０個はダメ)
filter(条件)　条件を満たすもの　　複数
all() 　　全て
⭐︎order_by 並べ替え 順番
exclude=除外

lt=less than 〜より小さい
gt=greaten than 〜より大きい

======================
values いるものだけをとる
annotate データベースのデータの項目を追加できる
action 同じページに再びアクセスする 場合使わない

　　　　　　　　　　① 　　　  ② 　　　 ③
自分⭕️ 　　相手⭕️　Datetime  Datetime Datetime
自分⭕️ 　　相手❌　None      Datetime None
自分❌　　 相手⭕️　Datetime  None     None
自分❌　　 相手❌　None      None     None


メッセージの送信する所をフォームという
HTMLの構成について
base.html
base…元になっている
→全体的な共通部分を書くところ

index.html
→一つ一つ違う固有部分を書くところ
base.htmlを元にしますと宣言
→base.htmlにindex.htmlを連れ込める

register 登録する
method…方法
valid…有効
auth.authenticate…認証
redirect…アクセスしてください
submit…送る/提出する
exclude=除外
=====================
=…代入
==…等しい
label…ものが何かを証明するような名札
form…掲示板
formがあるときはほぼほぼpostの方法
cleaned_date いらないものを掃除して必要な物を取ってきてくれる
is_valid 入力情報が適切かどうか

get…ただのアクセス
post…会員データの送信
クラスベースビュー…

自分以外　→ ログインしているUser




