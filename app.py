from flask import Flask, render_template, request
from recommender import MovieRecommender

app = Flask(__name__)

# load model saat server start
recsys = MovieRecommender("data/movies.csv")

@app.route("/", methods=["GET"])
def index():
    titles = recsys.get_titles()
    return render_template("index.html", titles=titles)

@app.route("/recommend", methods=["POST"])
def recommend():
    title = request.form.get("title", "")
    top_n = int(request.form.get("top_n", 10))

    results = recsys.recommend(title, top_n=top_n)

    # Precision@5 (tetap dihitung dari Top-5 walau user minta Top-N lain)
    p_at_5 = recsys.precision_at_k(title, k=5)

    return render_template(
        "results.html",
        query=title,
        results=results,
        p_at_5=p_at_5
    )

if __name__ == "__main__":
    app.run(debug=True)