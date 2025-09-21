from flask import Flask , request, jsonify
from optimizer import RouteOptimizer
import geocoder

app = Flask(__name__)
optimizer = RouteOptimizer()

@app.route('/api/optimize', methods=['POST'])
def optimize():
    data = request.get_json(force=True)
    distance_km = data.get("distance_km")
    mode = data.get("mode", "round_trip")
    
    g = geocoder.ip('me')
    
    if g.ok:
        start = tuple((g.latlng[0], g.latlng[1]))
    
    if not start or not distance_km:
        return jsonify({"error": "start and distance km required"}), 400
    
    try:
        routes = optimizer.find_routes(start, distance_km, mode=mode)
        return jsonify({"routes": routes})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
if __name__ == '__main__':
    app.run(debug=True)