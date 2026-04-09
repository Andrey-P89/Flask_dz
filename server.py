import flask
from flask import request, jsonify
from flask.views import MethodView

from db import Session, Ad

from error import HttpError
from schema import validate, CreateAd, UpdateAd

app = flask.Flask("app")


@app.errorhandler(HttpError)
def error_handler(error: HttpError):
    http_response = jsonify({"error": error.message})
    http_response.status_code = error.status_code
    return http_response


@app.before_request
def before_request():
    session = Session()
    request.session = session


@app.after_request
def after_request(response: flask.Response):
    if hasattr(request, 'session'):
        request.session.close()
    return response


def get_ad_by_id(ad_id):
    ad = request.session.get(Ad, ad_id)
    if ad is None:
        raise HttpError(404, "Advertisement not found")
    return ad


class AdView(MethodView):
    def get(self, ad_id):
        ad = get_ad_by_id(ad_id)
        return jsonify(ad.dict)


    def post(self):
        json_data = validate(CreateAd, request.json)
        ad = Ad(
            title=json_data["title"],
            description=json_data["description"],
            owner_id=json_data["owner_id"]
        )
        request.session.add(ad)
        request.session.commit()
        return jsonify(ad.dict)


    def patch(self, ad_id: int):
        json_data = validate(UpdateAd, request.json)

        ad = get_ad_by_id(ad_id)
        if "title" in json_data:
            ad.title = json_data["title"]
        if "description" in json_data:
            ad.description = json_data["description"]
        if "owner_id" in json_data:
            ad.owner_id = json_data["owner_id"]
        request.session.commit()
        return jsonify(ad.dict)


    def delete(self, ad_id: int):
        ad = get_ad_by_id(ad_id)
        request.session.delete(ad)
        request.session.commit()
        return jsonify({"status": "deleted"})


ad_view = AdView.as_view("as_view")
app.add_url_rule("/ad/", view_func=ad_view, methods=["POST"])
app.add_url_rule("/ad/<int:ad_id>", view_func=ad_view, methods=["GET", "PATCH", "DELETE"])

app.run()