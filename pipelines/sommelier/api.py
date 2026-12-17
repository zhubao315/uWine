"""AI Sommelier API endpoint for wine recommendations.

Simple HTTP API that can be consumed by frontend components.
Uses the recommendation engine from pipelines/sommelier/recommendation.py
"""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

# Ensure the repo root is importable regardless of how this script is invoked.
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from pipelines.sommelier.recommendation import (
    load_wine_database,
    recommend_wines,
)


class SommelierAPIHandler(BaseHTTPRequestHandler):
    """HTTP request handler for sommelier API."""
    
    def do_GET(self):
        """Handle GET requests."""
        parsed = urlparse(self.path)
        
        if parsed.path == "/api/sommelier/recommend":
            self.handle_recommendation(parsed)
        elif parsed.path == "/api/sommelier/wines":
            self.handle_list_wines()
        else:
            self.send_error(404, "Not Found")
    
    def handle_recommendation(self, parsed):
        """Handle recommendation requests."""
        query = parse_qs(parsed.query)

        # Parse preferences from query parameters. Only dimensions the engine
        # actually scores are accepted; unknown params are ignored.
        preferences: dict = {}

        for key in ("body", "tannin", "acidity", "sweetness"):
            if key in query and query[key][0]:
                preferences[key] = query[key][0]

        if "food" in query and query["food"][0]:
            preferences["food_pairing"] = query["food"][0]

        # Get top N recommendations
        top_n = 5
        if "top" in query:
            try:
                top_n = max(1, min(int(query["top"][0]), 20))
            except ValueError:
                pass

        color = query.get("color", [None])[0]
        if color and color not in ("red", "white"):
            color = None

        # Generate recommendations
        try:
            wines = load_wine_database()
            recommendations = recommend_wines(preferences, wines, top_n=top_n, color=color)

            # Send response
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

            response = {
                "status": "success",
                "preferences": preferences,
                "color_filter": color,
                "recommendations": recommendations,
            }
            
            self.wfile.write(json.dumps(response, ensure_ascii=False, indent=2).encode("utf-8"))
        
        except Exception as e:
            self.send_error(500, f"Internal Server Error: {str(e)}")
    
    def handle_list_wines(self):
        """Handle wine listing requests."""
        try:
            wines = load_wine_database()
            
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            
            response = {
                "status": "success",
                "count": len(wines),
                "wines": wines[:20],  # Limit to first 20 for now
            }
            
            self.wfile.write(json.dumps(response, ensure_ascii=False, indent=2).encode("utf-8"))
        
        except Exception as e:
            self.send_error(500, f"Internal Server Error: {str(e)}")
    
    def log_message(self, format, *args):
        """Suppress default logging."""
        pass


def run_server(port: int = 8765):
    """Run the sommelier API server."""
    server_address = ("", port)
    httpd = HTTPServer(server_address, SommelierAPIHandler)
    
    print(f"🍷 AI Sommelier API Server")
    print(f"========================")
    print(f"Listening on http://localhost:{port}")
    print(f"\nEndpoints:")
    print(f"  GET /api/sommelier/recommend?body=medium&food=red_meat&top=5")
    print(f"  GET /api/sommelier/wines")
    print(f"\nPress Ctrl+C to stop")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        httpd.shutdown()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Sommelier API Server")
    parser.add_argument("--port", type=int, default=8765, help="Port to listen on")
    
    args = parser.parse_args()
    run_server(args.port)
