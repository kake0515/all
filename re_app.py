import random
from flask import Flask, render_template,session, url_for, request
app = Flask(__name__)

#セッション利用のための定義
app.secret_key = 'quiz_key'

#問題をリストと辞書で定義
ALL_QUIZ_DATA = {
    "question_01": {
        "title": "個人情報",
        "questions": [
            {"id": 1,"text": "日本の国際電話識別番号「+」と国番号を組み合わせた番号は何？", "options": ["+82", "+86", "+81"], "correct": 2},
            {"id": 2,"text": "ターゲットに対して「必ず利益を得られる」というような文言で投資話を持ち掛け、最終的に金銭などを騙し取る詐欺はどれ？", "options": ["SNS型ロマンス詐欺", "SNS型投資詐欺", "チケット詐欺"], "correct": 1},
            {"id": 3,"text": "架空料金請求詐欺で実際にあった気を付けるべき手口は？", "options": ["宗教の勧誘の際に請求された", "法務省や裁判所などの名称で自宅にはがきが送付された", "入ったBarで法外な料金を請求された"], "correct": 1},
            {"id": 4,"text": "融資保証金詐欺の手口で気を付けるべきことは？", "options": ["無担保、低金利、保証人不要で融資可能」などと書かれたハガキ", "警官と名乗る人物からの電話", "国勢調査のハガキ"], "correct": 0},
            {"id": 5,"text": "男性の被害者でもっとも多い年齢は？", "options": ["10~20代", "30~40代", "50~60代"], "correct": 2},
        ]
    },
    "question_02": {
        "title": "特殊詐欺",
        "questions": [
            {"id": 1,"text": "オレオレ詐欺で犯人がよく使う手口として正しいものはどれ？","options": ["警察署に直接出向いて説明を行う","家族になりすまし、事故やトラブルを理由に現金を要求する","銀行窓口で正式な手続きを行わせる"],"correct": 1},
            {"id": 2,"text": "キャッシュカード詐欺盗で実際に多い手口はどれ？","options": ["銀行員を名乗り暗証番号を電話で聞き出す","警察官や銀行協会を名乗りカードを回収すると言って自宅を訪れる","ATMの前で直接カードを奪い取る"],"correct": 1},
            {"id": 3,"text": "還付金詐欺で犯人が被害者に指示する行動として多いものはどれ？","options": ["役所の窓口に直接行かせる","ATMを操作させ、指定口座に送金させる","書類を郵送で提出させる"],"correct": 1},
            {"id": 4,"text": "警察官を名乗る特殊詐欺で、不自然な点として正しいものはどれ？","options": ["捜査内容を電話だけで詳しく説明する","警察署の代表番号を案内する","相談窓口を案内する"],"correct": 0},
            {"id": 5,"text": "特殊詐欺の被害を防ぐために最も有効な行動はどれ？","options": ["相手の話を最後まで聞く","一度電話を切り、家族や警察に相談する","その場で指示に従って対応する"],"correct": 1}
        ]
    }
}

@app.route('/')
def top():
    return render_template("top.html")

# カテゴリーを返す関数
@app.route('/go_category')
def go_category():
    categories = [{"id": k, "title": v["title"]} for k, v in ALL_QUIZ_DATA.items()]
    return render_template("category.html", categories=categories)

# GETでカテゴリーを返す、POSTでカテゴリを保存してランダムに出題
@app.route('/category', methods=['GET', 'POST'])
def category():
    if request.method == 'GET':
        categories = [{"id": k, "title": v["title"]} for k, v in ALL_QUIZ_DATA.items()]
        return render_template("category.html", categories=categories)

    #カテゴリーをうけとる
    cat_id = request.form.get("category_id")
    # ランダム
    all_question = ALL_QUIZ_DATA[cat_id]["questions"]
    select_question = random.sample(all_question, 5)

    # セッションに保存
    session['current_category'] = cat_id
    session['selected_q_ids'] = [q['id'] for q in select_question]
    session['current_index'] = 0   # 何問目かのカウント
    session['score'] = 0           # 正解数
    session.permanent = True

    # ここで5問まとめて渡していた
    # return render_template(
    #     "question.html",
    #     title=ALL_QUIZ_DATA[cat_id]["title"],
    #     questions=select_question
    # )

    # 1問目を表示
    return render_question()

# question用の処理を関数として分離（ルートは作らない）
def render_question():
    cat_id = session.get('current_category')
    q_ids = session.get('selected_q_ids')
    index = session.get('current_index')

    q_id = q_ids[index]
    question = next(
        q for q in ALL_QUIZ_DATA[cat_id]["questions"] if q["id"] == q_id
    )

    return render_template(
        "question.html",
        index=index + 1,
        q_id=q_id,
        text=question["text"],
        options=question["options"]
    )

@app.route('/answer', methods=['POST'])
def answer():
    cat_id = session.get('current_category')
    q_ids = session.get('selected_q_ids')
    index = session.get('current_index')

    questions_all = ALL_QUIZ_DATA[cat_id]["questions"]

    # 現在の問題
    q_id = q_ids[index]
    target_q = next(q for q in questions_all if q["id"] == q_id)

    # ユーザーの回答
    user_choice = request.form.get("answer")
    #回答があり正解の番号があればスコアを加算
    if user_choice is not None and int(user_choice) == target_q["correct"]:
        session['score'] += 1

    # 次の問題へ
    session['current_index'] += 1

    # 修正前の「5問まとめて集計」の処理
    # for i, q_id in enumerate(q_ids):
    #     user_choice = request.form.get(f'answer_{i}')
    #     target_q = next(q for q in questions_all if q["id"] == q_id)
    #     if user_choice is not None and int(user_choice) == target_q["correct"]:
    #         score += 1

    # 5問終了したら結果画面
    if session['current_index'] >= 5:
        return render_template(
            "result.html",
            count=session['score']
        )

    # まだ問題が残っていれば次の問題を表示
    return render_question()

@app.route('/error')
def error():
    return render_template("error.html")

if __name__ == '__main__':
    app.run(debug=True)
