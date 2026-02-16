from flask import Flask, jsonify, render_template, request
import math

app = Flask(__name__)


def simulate(mass_kg, angle_deg, force_n, drag, gravity):
    """Simulate a ball throw and return the flight path."""
    # Convert angle from degrees to radians (what sin and cos need)
    angle_rad = math.radians(angle_deg)

    # Calculate starting speed using impulse: F * t = m * v
    throw_time = 0.2  # seconds -- how long your arm pushes the ball
    speed = (force_n * throw_time) / mass_kg

    # Split speed into horizontal and vertical parts
    vx = speed * math.cos(angle_rad)  # forward speed
    vy = speed * math.sin(angle_rad)  # upward speed

    # Starting position
    x = 0.0
    y = 0.0

    # Time step for simulation
    dt = 0.01  # 0.01 seconds per step

    # Store the path so we can draw it later
    path = [{"x": round(x, 3), "y": round(y, 3)}]

    # Keep stepping until the ball hits the ground
    max_steps = 50000  # safety limit so we don't loop forever
    for step in range(max_steps):
        # Calculate current total speed
        total_speed = math.sqrt(vx * vx + vy * vy)

        # Air resistance slows the ball (acts opposite to motion)
        if total_speed > 0:
            drag_ax = -drag * vx * total_speed / mass_kg
            drag_ay = -drag * vy * total_speed / mass_kg
        else:
            drag_ax = 0
            drag_ay = 0

        # Update speeds: gravity pulls down, drag slows everything
        ax = drag_ax
        ay = -gravity + drag_ay

        vx = vx + ax * dt
        vy = vy + ay * dt

        # Move the ball
        x = x + vx * dt
        y = y + vy * dt

        # Save position every 5 steps (to keep the path a reasonable size)
        if step % 5 == 0:
            path.append({"x": round(x, 3), "y": round(y, 3)})

        # Stop if the ball hits the ground (and it has been in the air)
        if y < 0 and step > 5:
            # Interpolate to find exact landing spot
            prev_y = path[-1]["y"] if len(path) > 1 else 0
            y = 0
            path.append({"x": round(x, 3), "y": 0})
            break

    # Calculate stats
    distance = round(x, 2)
    max_height = round(max(p["y"] for p in path), 2)
    flight_time = round(step * dt, 2)

    return {
        "path": path,
        "distance": distance,
        "max_height": max_height,
        "flight_time": flight_time,
        "initial_speed": round(speed, 2),
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/throw", methods=["POST"])
def throw():
    data = request.get_json()
    mass = max(0.1, min(10, float(data.get("mass", 0.5))))
    angle = max(1, min(89, float(data.get("angle", 45))))
    force = max(1, min(200, float(data.get("force", 50))))
    drag = max(0, min(0.5, float(data.get("drag", 0))))
    gravity = max(0.1, min(30, float(data.get("gravity", 9.8))))
    result = simulate(mass, angle, force, drag, gravity)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)