# Ball Throw Physics! Build Your Own Throwing Simulator

> **What we're building:** A colorful website where you throw a ball and watch it fly through the air!
> You'll use sliders to change the throwing angle, how hard you throw, how heavy the ball is,
> how much the air slows it down, and even change gravity. The ball leaves a rainbow trail
> as it flies and shows you how far it went!

---

## Part 1: Setting Up Your Project

You already have **Cursor** (your code editor) and your project folder ready. Now we need to set up a few things inside the project.

---

### Step 1: Open the Terminal in Cursor

In Cursor, open the built-in terminal:
1. Go to the menu: **Terminal > New Terminal** (or press `` Ctrl + ` ``)
2. A terminal panel appears at the bottom of Cursor

This terminal is already pointed at your project folder -- no need to navigate anywhere.

Confirm Python is installed by typing this and pressing Enter:

```bash
python3 --version
```

You should see something like `Python 3.11.5` (any number starting with 3). If you get an error, you'll need to install Python from [https://www.python.org/downloads/](https://www.python.org/downloads/) first.

---

### Step 2: Create a Virtual Environment

**What is a virtual environment (venv)?** It's like a private box for your project's tools. Instead of installing libraries everywhere on your computer (which can cause conflicts between projects), a venv keeps everything isolated to *this* project only. This is a best practice that professional developers always follow.

In your terminal, type:

```bash
python3 -m venv venv
```

> **What this does:** `python3 -m venv` tells Python to create a virtual environment. The second `venv` is the name of the folder it creates. You'll see a new `venv/` folder appear in your project.

Now **activate** the virtual environment:

```bash
source venv/bin/activate
```

> **What this does:** "Activating" means telling your terminal: "From now on, use the Python and libraries inside this venv folder, not the ones installed globally."

You'll know it worked because your terminal prompt will now start with `(venv)` like this:

```
(venv) jchiu@Mac ball-throw %
```

**Important:** You need to activate the venv every time you open a new terminal. But Cursor can do this automatically -- we'll cover that in a moment.

---

### Step 3: Install Flask and Create the Templates Folder

**What is Flask?** Flask is a tool (called a "library") that helps Python run a website. Without Flask, Python wouldn't know how to talk to a web browser.

With your venv activated (you should see `(venv)` in your prompt), type:

```bash
pip install flask
```

> **Note:** Inside a venv, you use `pip` (not `pip3`). The venv already knows which Python to use.

You'll see some text scroll by. When it's done, Flask is installed *only* inside your venv -- clean and contained!

Now create the templates folder that Flask needs:

```bash
mkdir templates
```

> **What this does:** Creates a folder called `templates`. Flask requires this specific folder name to find our web page.

Your folder structure now looks like this:

```
ball-throw/
    venv/           <-- your virtual environment (don't edit anything in here)
    templates/      <-- where our web page will go
```

**Tip -- Auto-activate venv in Cursor:** Cursor can automatically activate your venv every time you open a terminal. Go to **Settings > search "python venv"** -- or just activate it manually each time with `source venv/bin/activate`.

That's it for setup! Now let's learn the physics.

---

## Part 2: The Physics (How Balls Fly Through the Air!)

Imagine you throw a ball at an angle. What happens?

```
          . _ .
        .       .    <-- the ball's path (a curve!)
      .           .
    .               .
   /                  .
  / angle              .
 /_______________________.____
THROW                    LAND
         distance
```

Two things are happening at the same time:

1. **The ball moves forward** (horizontally) -- because you threw it
2. **Gravity pulls the ball down** (vertically) -- it goes up, slows down, then falls

### The Throw: Turning Force Into Speed

When you throw a ball, your arm pushes it for a short time. This gives the ball its starting speed.

```
Starting Speed = (Throw Force x Throw Time) / Ball Weight
```

We use `Throw Time = 0.2 seconds` (about how long your arm pushes the ball during a throw).

> **Example:** If you throw with 50 Newtons of force and the ball weighs 0.5 kg:
> Starting Speed = (50 x 0.2) / 0.5 = **20 m/s** (about 45 mph -- a decent throw!)

### Splitting the Speed Into Two Directions

The throwing angle decides how much speed goes forward vs. up:

```
         / | up speed (vertical)
        /  |
       /   |
      / @  |
     /_____|
  forward speed (horizontal)

  @ = throwing angle
```

```
Forward Speed = Starting Speed x cos(angle)
Up Speed      = Starting Speed x sin(angle)
```

- **Low angle (like 10 degrees):** Mostly forward, not much up. The ball flies fast and low.
- **High angle (like 80 degrees):** Mostly up, not much forward. The ball goes really high but not far.
- **45 degrees:** Equal mix. This gives the **longest distance** (without air resistance)!

### Gravity: What Pulls the Ball Down

Every moment, gravity makes the ball's up-speed a tiny bit slower. Eventually the ball stops going up and starts falling.

```
Vertical Speed change = -gravity x time
```

On Earth, `gravity = 9.8 m/s²`. The minus sign means it works *against* the upward motion.

### Air Resistance: The Wind Fighting Back

When the ball moves through the air, the air pushes back. The faster the ball goes, the harder the air pushes.

```
Air Drag Force = -drag coefficient x speed
```

- `drag coefficient = 0` means no air resistance (like throwing in outer space!)
- `drag coefficient = 0.5` means a lot of air resistance (like throwing a beach ball)

The drag **slows down** both the forward speed and the vertical speed.

### Putting It All Together: The Simulation

We can't solve this with one simple equation (air resistance makes it complicated!). Instead, we use a trick called **simulation**: we move the ball a tiny step at a time.

Each tiny time step (like 0.01 seconds):
1. Calculate how much air drag is slowing the ball
2. Update the horizontal speed (drag slows it)
3. Update the vertical speed (gravity + drag slow it)
4. Move the ball to its new position
5. Repeat until the ball hits the ground!

```
Horizontal acceleration = -drag x horizontal speed / mass
Vertical acceleration   = -gravity - drag x vertical speed / mass
```

**Example with no air resistance:**
- Ball = 0.5 kg, Angle = 45°, Force = 50 N, gravity = 9.8
- Starting Speed = (50 x 0.2) / 0.5 = 20 m/s
- Forward Speed = 20 x cos(45°) = 14.14 m/s
- Up Speed = 20 x sin(45°) = 14.14 m/s
- Distance = about **40.8 meters** (the length of a basketball court!)

---

## Part 3: Building the Backend (app.py)

The **backend** is the "brain" of our app. It does all the math. We'll write it in Python.

---

### Step 4: Create app.py

In Cursor, create a new file:
1. In the file explorer on the left, right-click and choose **New File**
2. Name it `app.py`
3. Make sure it's in your project's root folder (not inside `templates` or `venv`)

Now type this code exactly. I'll explain every line below:

```python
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
```

### Line-by-line explanation:

**Line 1:** `from flask import Flask, jsonify, render_template, request`
> This loads Flask's tools into our program. Think of it like getting your toolbox before starting a project.
> - `Flask` = the main tool that creates our website
> - `jsonify` = converts Python data into JSON (a format that web browsers understand)
> - `render_template` = loads our HTML web page file
> - `request` = reads data that the browser sends to us

**Line 2:** `import math`
> This loads Python's math tools. We need `sin`, `cos`, `radians`, and `sqrt` for our physics.

**Line 4:** `app = Flask(__name__)`
> This creates our web app. Think of it as building an empty website that we'll add pages to.

**Lines 7-71:** `def simulate(mass_kg, angle_deg, force_n, drag, gravity):`
> This is a **function** -- a reusable block of code that does a specific job. This one simulates the entire ball flight!
>
> - `angle_rad = math.radians(angle_deg)` -- Converts degrees to radians (the unit that `sin` and `cos` need)
> - `speed = (force_n * throw_time) / mass_kg` -- Calculates starting speed from the throw force (impulse formula)
> - `vx = speed * math.cos(angle_rad)` -- The forward part of the speed
> - `vy = speed * math.sin(angle_rad)` -- The upward part of the speed
> - `dt = 0.01` -- We simulate in tiny time steps of 1/100th of a second
> - The `for` loop runs the simulation step by step:
>   - Calculates air drag based on current speed
>   - Updates the speeds (`vx` and `vy`) based on gravity and drag
>   - Moves the ball's position (`x` and `y`)
>   - Saves the position to the `path` list
>   - Stops when the ball hits the ground (`y < 0`)
> - `path` is a list of points that traces the ball's flight -- the frontend uses this to draw the curve
> - `return { ... }` sends back the path, distance, max height, flight time, and initial speed

**Lines 74-76:** `@app.route("/")`
> This tells Flask: "When someone visits the main page of our website, do this." The `/` means the home page.
> `render_template("index.html")` loads and sends our HTML file from the `templates` folder.

**Lines 79-88:** `@app.route("/api/throw", methods=["POST"])`
> This creates an **API endpoint** -- a special address where the browser can send data and get answers back.
> - `request.get_json()` reads the data the browser sent (mass, angle, force, drag, gravity)
> - `max(..., min(...))` clamps the values to safe ranges (mass can't be negative or enormous)
> - `simulate(...)` runs the physics simulation
> - `jsonify(result)` sends the answer back to the browser

**Lines 91-92:** `if __name__ == "__main__": app.run(debug=True)`
> This starts the web server when you run the file. `debug=True` means if you make changes, the server restarts automatically.

---

## Part 4: Building the Frontend (templates/index.html)

The **frontend** is what the user sees and interacts with -- the colorful web page with sliders and the ball animation.

Create a new file called `index.html` and save it **inside the `templates` folder**.

We'll build this step by step. Each step adds a piece to the file.

---

### Step 5: The HTML Skeleton

Type this into your `index.html` file. This is the basic structure every web page needs:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ball Throw!</title>
    <style>
        /* Our styles will go here in Step 6 */
    </style>
</head>
<body>
    <!-- Our page content will go here in Steps 7-9 -->

    <script>
        // Our JavaScript code will go here in Step 10
    </script>
</body>
</html>
```

**What each part means:**
- `<!DOCTYPE html>` -- Tells the browser "this is a modern web page"
- `<html lang="en">` -- The start of everything. `lang="en"` means English.
- `<head>` -- Information *about* the page (title, styles) -- the user doesn't see this directly
- `<meta charset="UTF-8">` -- Lets us use special characters (like degree symbols)
- `<title>` -- The text that appears in the browser tab
- `<style>` -- Where we put our colors, fonts, and layout rules (CSS)
- `<body>` -- Everything the user actually sees on the page
- `<script>` -- Where we put our interactive code (JavaScript)

---

### Step 6: Add the CSS Styles

Replace the `<style>` section (where it says "Our styles will go here in Step 6") with this:

```html
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Comic Sans MS', 'Chalkboard SE', cursive;
            background: linear-gradient(135deg, #E1F5FE, #F3E5F5);
            min-height: 100vh;
            padding: 20px;
        }

        h1 {
            text-align: center;
            color: #E65100;
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        }

        .subtitle {
            text-align: center;
            color: #BF360C;
            font-size: 1.1em;
            margin-bottom: 20px;
        }

        .container {
            display: flex;
            gap: 20px;
            max-width: 1200px;
            margin: 0 auto;
            flex-wrap: wrap;
            justify-content: center;
        }

        .panel {
            background: white;
            border-radius: 20px;
            padding: 25px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }

        .controls-panel {
            flex: 0 0 340px;
        }

        .canvas-panel {
            flex: 1;
            min-width: 500px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        h2 {
            color: #1565C0;
            margin-bottom: 15px;
            font-size: 1.4em;
        }

        .slider-group {
            margin-bottom: 18px;
        }

        .slider-group label {
            display: block;
            color: #4A148C;
            font-weight: bold;
            margin-bottom: 5px;
            font-size: 1.0em;
        }

        .slider-group input[type="range"] {
            width: 100%;
            height: 12px;
            border-radius: 6px;
            background: #BBDEFB;
            outline: none;
            -webkit-appearance: none;
            appearance: none;
        }

        .slider-group input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            background: #1565C0;
            cursor: pointer;
            border: 3px solid white;
            box-shadow: 0 2px 6px rgba(0,0,0,0.2);
        }

        .slider-value {
            display: inline-block;
            background: #1565C0;
            color: white;
            padding: 2px 10px;
            border-radius: 10px;
            font-weight: bold;
            font-size: 0.9em;
            margin-top: 5px;
        }

        .throw-btn {
            width: 100%;
            padding: 15px;
            font-size: 1.4em;
            font-family: 'Comic Sans MS', 'Chalkboard SE', cursive;
            font-weight: bold;
            color: white;
            background: linear-gradient(135deg, #FF6D00, #FF9100);
            border: none;
            border-radius: 15px;
            cursor: pointer;
            margin: 15px 0;
            box-shadow: 0 4px 10px rgba(255,109,0,0.3);
            transition: transform 0.1s;
        }

        .throw-btn:hover {
            transform: scale(1.05);
        }

        .throw-btn:active {
            transform: scale(0.95);
        }

        .results {
            background: #FFF3E0;
            border-radius: 15px;
            padding: 15px;
            margin-top: 10px;
        }

        .results h3 {
            color: #E65100;
            margin-bottom: 10px;
        }

        .result-row {
            display: flex;
            justify-content: space-between;
            padding: 4px 0;
            border-bottom: 1px dashed #FFE0B2;
            color: #BF360C;
            font-size: 0.95em;
        }

        .result-row:last-child {
            border-bottom: none;
        }

        .result-value {
            font-weight: bold;
        }

        canvas {
            border-radius: 15px;
            border: 3px solid #E0E0E0;
            background: #E8F5E9;
        }

        .formula-note {
            text-align: center;
            color: #999;
            font-size: 0.8em;
            margin-top: 8px;
        }
    </style>
```

**What this CSS does (the highlights):**
- `body` -- Sets a fun cursive font and a blue-to-purple gradient background
- `h1` -- Makes the title big and orange (like a ball on fire!)
- `.container` with `display: flex` -- Places the controls and canvas side by side
- `.panel` -- White rounded cards with soft shadows
- `input[type="range"]` -- Makes the sliders blue with big round thumbs (easy to grab!)
- `.throw-btn` -- A big orange "THROW!" button with a hover animation
- `.results` -- A warm orange box for showing the results
- `canvas` -- Rounded corners and a light green background (like a grass field)

---

### Step 7: Add the Controls (Sliders and Button)

Replace the comment `<!-- Our page content will go here in Steps 7-9 -->` with all of the following (Steps 7, 8, and 9 content together):

```html
    <h1>Ball Throw!</h1>
    <p class="subtitle">How far can you throw? Change the settings and find out!</p>

    <div class="container">
        <!-- LEFT SIDE: Controls and Results -->
        <div class="panel controls-panel">
            <h2>Controls</h2>

            <div class="slider-group">
                <label>Throwing Angle: <span class="slider-value" id="angle-val">45°</span></label>
                <input type="range" id="angle" min="1" max="89" step="1" value="45">
            </div>

            <div class="slider-group">
                <label>Throw Force: <span class="slider-value" id="force-val">50 N</span></label>
                <input type="range" id="force" min="1" max="200" step="1" value="50">
            </div>

            <div class="slider-group">
                <label>Ball Weight: <span class="slider-value" id="mass-val">0.5 kg</span></label>
                <input type="range" id="mass" min="0.1" max="10" step="0.1" value="0.5">
            </div>

            <div class="slider-group">
                <label>Air Resistance: <span class="slider-value" id="drag-val">0.00</span></label>
                <input type="range" id="drag" min="0" max="0.5" step="0.01" value="0">
            </div>

            <div class="slider-group">
                <label>Gravity: <span class="slider-value" id="gravity-val">9.8 m/s²</span></label>
                <input type="range" id="gravity" min="0.1" max="30" step="0.1" value="9.8">
            </div>

            <button class="throw-btn" id="throw-btn">THROW!</button>

            <div class="results">
                <h3>Results</h3>
                <div class="result-row">
                    <span>Distance:</span>
                    <span class="result-value" id="r-distance">-- m</span>
                </div>
                <div class="result-row">
                    <span>Max Height:</span>
                    <span class="result-value" id="r-height">-- m</span>
                </div>
                <div class="result-row">
                    <span>Flight Time:</span>
                    <span class="result-value" id="r-time">-- s</span>
                </div>
                <div class="result-row">
                    <span>Launch Speed:</span>
                    <span class="result-value" id="r-speed">-- m/s</span>
                </div>
            </div>
        </div>

        <!-- RIGHT SIDE: Animation Canvas -->
        <div class="panel canvas-panel">
            <h2>Watch It Fly!</h2>
            <canvas id="scene" width="600" height="400"></canvas>
            <p class="formula-note">Distance depends on angle, force, weight, air resistance, and gravity!</p>
        </div>
    </div>
```

**What each piece means:**

- `<h1>` -- The big title at the top
- `<input type="range">` -- A slider! The user drags it left and right.
  - `min` and `max` set the range
  - `step` is how much it changes per tiny drag
  - `value` is where it starts
  - `id` gives it a name so JavaScript can find it
- `<button>` -- A big clickable button that triggers the throw
- The `results` section has rows that will be filled with numbers by JavaScript
- `<canvas>` -- A drawing area. JavaScript will draw our sky, ground, and ball here.
  - `width="600" height="400"` sets the size in pixels

---

### Step 8-9: (Already included above)

The results display and canvas are included in the HTML from Step 7. Everything is in one clean block.

---

### Step 10: Add the JavaScript

This is the biggest step. Replace the comment `// Our JavaScript code will go here in Step 10` with the following:

```javascript
        // ============================================
        // STEP 10a: Get references to HTML elements
        // ============================================
        const angleSlider = document.getElementById("angle");
        const forceSlider = document.getElementById("force");
        const massSlider = document.getElementById("mass");
        const dragSlider = document.getElementById("drag");
        const gravitySlider = document.getElementById("gravity");

        const angleVal = document.getElementById("angle-val");
        const forceVal = document.getElementById("force-val");
        const massVal = document.getElementById("mass-val");
        const dragVal = document.getElementById("drag-val");
        const gravityVal = document.getElementById("gravity-val");

        const throwBtn = document.getElementById("throw-btn");
        const canvas = document.getElementById("scene");
        const ctx = canvas.getContext("2d");

        // These will hold the simulation results
        let flightPath = [];
        let animIndex = 0;
        let isAnimating = false;
        let resultData = null;

        // ============================================
        // STEP 10b: Update slider display values
        // ============================================
        function updateLabels() {
            angleVal.textContent = angleSlider.value + "\u00B0";
            forceVal.textContent = forceSlider.value + " N";
            massVal.textContent = parseFloat(massSlider.value).toFixed(1) + " kg";
            dragVal.textContent = parseFloat(dragSlider.value).toFixed(2);
            gravityVal.textContent = parseFloat(gravitySlider.value).toFixed(1) + " m/s\u00B2";
        }

        angleSlider.addEventListener("input", updateLabels);
        forceSlider.addEventListener("input", updateLabels);
        massSlider.addEventListener("input", updateLabels);
        dragSlider.addEventListener("input", updateLabels);
        gravitySlider.addEventListener("input", updateLabels);

        // ============================================
        // STEP 10c: Talk to the Python backend
        // ============================================
        async function doThrow() {
            const mass = parseFloat(massSlider.value);
            const angle = parseFloat(angleSlider.value);
            const force = parseFloat(forceSlider.value);
            const drag = parseFloat(dragSlider.value);
            const gravity = parseFloat(gravitySlider.value);

            let data;
            try {
                const response = await fetch("/api/throw", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ mass, angle, force, drag, gravity })
                });
                data = await response.json();
            } catch (e) {
                // Fallback: compute locally if server is not running
                const throwTime = 0.2;
                const speed = (force * throwTime) / mass;
                const rad = angle * Math.PI / 180;
                let vx = speed * Math.cos(rad);
                let vy = speed * Math.sin(rad);
                let x = 0, y = 0;
                const dt = 0.01;
                const path = [{ x: 0, y: 0 }];

                for (let step = 0; step < 50000; step++) {
                    const totalSpeed = Math.sqrt(vx * vx + vy * vy);
                    let dax = 0, day = 0;
                    if (totalSpeed > 0) {
                        dax = -drag * vx * totalSpeed / mass;
                        day = -drag * vy * totalSpeed / mass;
                    }
                    vx += dax * dt;
                    vy += (-gravity + day) * dt;
                    x += vx * dt;
                    y += vy * dt;

                    if (step % 5 === 0) {
                        path.push({ x: +x.toFixed(3), y: +y.toFixed(3) });
                    }
                    if (y < 0 && step > 5) {
                        y = 0;
                        path.push({ x: +x.toFixed(3), y: 0 });
                        data = {
                            path: path,
                            distance: +x.toFixed(2),
                            max_height: +Math.max(...path.map(p => p.y)).toFixed(2),
                            flight_time: +(step * dt).toFixed(2),
                            initial_speed: +speed.toFixed(2)
                        };
                        break;
                    }
                }
                if (!data) {
                    data = { path: path, distance: +x.toFixed(2), max_height: 0, flight_time: 0, initial_speed: +speed.toFixed(2) };
                }
            }

            resultData = data;
            flightPath = data.path;
            animIndex = 0;
            isAnimating = true;

            // Update results display
            document.getElementById("r-distance").textContent = data.distance.toFixed(1) + " m";
            document.getElementById("r-height").textContent = data.max_height.toFixed(1) + " m";
            document.getElementById("r-time").textContent = data.flight_time.toFixed(2) + " s";
            document.getElementById("r-speed").textContent = data.initial_speed.toFixed(1) + " m/s";
        }

        throwBtn.addEventListener("click", doThrow);

        // ============================================
        // STEP 10d: Draw the scene on the canvas
        // ============================================
        function drawScene() {
            const W = canvas.width;
            const H = canvas.height;

            // Clear the canvas
            ctx.clearRect(0, 0, W, H);

            // Draw sky gradient
            const skyGrad = ctx.createLinearGradient(0, 0, 0, H);
            skyGrad.addColorStop(0, "#64B5F6");
            skyGrad.addColorStop(0.7, "#BBDEFB");
            skyGrad.addColorStop(1, "#E8F5E9");
            ctx.fillStyle = skyGrad;
            ctx.fillRect(0, 0, W, H);

            // Draw clouds
            ctx.fillStyle = "rgba(255,255,255,0.8)";
            drawCloud(100, 50, 40);
            drawCloud(300, 80, 30);
            drawCloud(480, 40, 35);

            // Draw sun
            ctx.fillStyle = "#FFD600";
            ctx.beginPath();
            ctx.arc(W - 60, 50, 30, 0, Math.PI * 2);
            ctx.fill();
            // Sun rays
            ctx.strokeStyle = "#FFD600";
            ctx.lineWidth = 2;
            for (let i = 0; i < 8; i++) {
                const a = (i / 8) * Math.PI * 2;
                ctx.beginPath();
                ctx.moveTo(W - 60 + Math.cos(a) * 35, 50 + Math.sin(a) * 35);
                ctx.lineTo(W - 60 + Math.cos(a) * 48, 50 + Math.sin(a) * 48);
                ctx.stroke();
            }

            // Ground level
            const groundY = H - 60;

            // Draw grass
            ctx.fillStyle = "#4CAF50";
            ctx.fillRect(0, groundY, W, H - groundY);
            // Grass blades
            ctx.strokeStyle = "#388E3C";
            ctx.lineWidth = 2;
            for (let x = 0; x < W; x += 10) {
                ctx.beginPath();
                ctx.moveTo(x, groundY);
                ctx.lineTo(x + 3, groundY - 8);
                ctx.stroke();
            }

            // Draw a little stick figure thrower
            const throwerX = 40;
            const throwerY = groundY;
            const throwAngle = parseFloat(angleSlider.value);
            drawThrower(throwerX, throwerY, throwAngle);

            // ============================================
            // STEP 10e: Draw the ball's flight path
            // ============================================
            if (flightPath.length > 1) {
                // Figure out scale to fit path on canvas
                const maxX = Math.max(...flightPath.map(p => p.x), 1);
                const maxY = Math.max(...flightPath.map(p => p.y), 1);
                const drawAreaW = W - 100;  // leave margins
                const drawAreaH = groundY - 40;
                const scaleX = drawAreaW / maxX;
                const scaleY = drawAreaH / maxY;
                const scale = Math.min(scaleX, scaleY);

                const offsetX = 60;  // start drawing from here
                const offsetY = groundY;  // ground is the baseline

                // How many points to draw (for animation)
                const pointsToDraw = isAnimating ? animIndex : flightPath.length;

                // Draw rainbow trail
                for (let i = 1; i < pointsToDraw && i < flightPath.length; i++) {
                    const prev = flightPath[i - 1];
                    const curr = flightPath[i];
                    const px = offsetX + prev.x * scale;
                    const py = offsetY - prev.y * scale;
                    const cx = offsetX + curr.x * scale;
                    const cy = offsetY - curr.y * scale;

                    // Rainbow color based on position in path
                    const hue = (i / flightPath.length) * 300;
                    ctx.strokeStyle = "hsl(" + hue + ", 80%, 55%)";
                    ctx.lineWidth = 3;
                    ctx.beginPath();
                    ctx.moveTo(px, py);
                    ctx.lineTo(cx, cy);
                    ctx.stroke();
                }

                // Draw the ball at current position
                if (pointsToDraw > 0 && pointsToDraw <= flightPath.length) {
                    const ballIdx = Math.min(pointsToDraw - 1, flightPath.length - 1);
                    const ball = flightPath[ballIdx];
                    const bx = offsetX + ball.x * scale;
                    const by = offsetY - ball.y * scale;

                    // Ball shadow
                    ctx.fillStyle = "rgba(0,0,0,0.15)";
                    ctx.beginPath();
                    ctx.ellipse(bx, groundY + 3, 10, 4, 0, 0, Math.PI * 2);
                    ctx.fill();

                    // Ball
                    const ballGrad = ctx.createRadialGradient(bx - 3, by - 3, 2, bx, by, 12);
                    ballGrad.addColorStop(0, "#FF5722");
                    ballGrad.addColorStop(0.7, "#D84315");
                    ballGrad.addColorStop(1, "#BF360C");
                    ctx.fillStyle = ballGrad;
                    ctx.beginPath();
                    ctx.arc(bx, by, 10, 0, Math.PI * 2);
                    ctx.fill();

                    // Ball shine
                    ctx.fillStyle = "rgba(255,255,255,0.4)";
                    ctx.beginPath();
                    ctx.arc(bx - 3, by - 3, 4, 0, Math.PI * 2);
                    ctx.fill();
                }

                // Draw landing flag when animation is done
                if (!isAnimating && flightPath.length > 1 && resultData) {
                    const lastPt = flightPath[flightPath.length - 1];
                    const flagX = offsetX + lastPt.x * scale;
                    const flagY = groundY;

                    // Flag pole
                    ctx.strokeStyle = "#333";
                    ctx.lineWidth = 2;
                    ctx.beginPath();
                    ctx.moveTo(flagX, flagY);
                    ctx.lineTo(flagX, flagY - 40);
                    ctx.stroke();

                    // Flag
                    ctx.fillStyle = "#FF6D00";
                    ctx.beginPath();
                    ctx.moveTo(flagX, flagY - 40);
                    ctx.lineTo(flagX + 25, flagY - 33);
                    ctx.lineTo(flagX, flagY - 26);
                    ctx.closePath();
                    ctx.fill();

                    // Distance label
                    ctx.fillStyle = "#BF360C";
                    ctx.font = "bold 16px 'Comic Sans MS', cursive";
                    ctx.textAlign = "center";
                    ctx.fillText(resultData.distance.toFixed(1) + " m", flagX, flagY - 45);
                    ctx.textAlign = "left";
                }
            }

            // Draw ground distance markers
            if (flightPath.length > 1) {
                const maxX = Math.max(...flightPath.map(p => p.x), 1);
                const drawAreaW = W - 100;
                const maxY = Math.max(...flightPath.map(p => p.y), 1);
                const drawAreaH = groundY - 40;
                const scaleX = drawAreaW / maxX;
                const scaleY = drawAreaH / maxY;
                const scale = Math.min(scaleX, scaleY);
                const offsetX = 60;

                // Draw distance marks every nice interval
                const interval = niceInterval(maxX);
                ctx.fillStyle = "#666";
                ctx.font = "11px 'Comic Sans MS', cursive";
                ctx.textAlign = "center";
                for (let d = 0; d <= maxX; d += interval) {
                    const mx = offsetX + d * scale;
                    ctx.fillText(d.toFixed(0) + "m", mx, groundY + 25);
                    ctx.strokeStyle = "#999";
                    ctx.lineWidth = 1;
                    ctx.beginPath();
                    ctx.moveTo(mx, groundY);
                    ctx.lineTo(mx, groundY + 5);
                    ctx.stroke();
                }
                ctx.textAlign = "left";
            }
        }

        // ============================================
        // STEP 10f: Helper drawing functions
        // ============================================
        function drawCloud(x, y, size) {
            ctx.beginPath();
            ctx.arc(x, y, size * 0.5, 0, Math.PI * 2);
            ctx.arc(x + size * 0.4, y - size * 0.2, size * 0.4, 0, Math.PI * 2);
            ctx.arc(x + size * 0.8, y, size * 0.45, 0, Math.PI * 2);
            ctx.arc(x + size * 0.4, y + size * 0.15, size * 0.35, 0, Math.PI * 2);
            ctx.fill();
        }

        function drawThrower(x, y, angleDeg) {
            const armAngle = -angleDeg * Math.PI / 180;

            // Body
            ctx.strokeStyle = "#5D4037";
            ctx.lineWidth = 3;

            // Legs
            ctx.beginPath();
            ctx.moveTo(x, y);
            ctx.lineTo(x - 8, y - 20);
            ctx.lineTo(x, y - 40);
            ctx.stroke();
            ctx.beginPath();
            ctx.moveTo(x, y);
            ctx.lineTo(x + 8, y - 20);
            ctx.lineTo(x, y - 40);
            ctx.stroke();

            // Torso
            ctx.beginPath();
            ctx.moveTo(x, y - 40);
            ctx.lineTo(x, y - 65);
            ctx.stroke();

            // Head
            ctx.fillStyle = "#FFCC80";
            ctx.beginPath();
            ctx.arc(x, y - 75, 10, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#5D4037";
            ctx.lineWidth = 2;
            ctx.stroke();

            // Eyes
            ctx.fillStyle = "#333";
            ctx.beginPath();
            ctx.arc(x + 3, y - 77, 1.5, 0, Math.PI * 2);
            ctx.fill();

            // Smile
            ctx.strokeStyle = "#333";
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.arc(x + 2, y - 73, 4, 0, Math.PI * 0.8);
            ctx.stroke();

            // Throwing arm (points in throw direction)
            ctx.strokeStyle = "#5D4037";
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(x, y - 58);
            ctx.lineTo(x + Math.cos(armAngle) * 22, y - 58 + Math.sin(armAngle) * 22);
            ctx.stroke();

            // Other arm
            ctx.beginPath();
            ctx.moveTo(x, y - 58);
            ctx.lineTo(x - 12, y - 48);
            ctx.stroke();
        }

        function niceInterval(maxVal) {
            // Pick a nice round interval for distance markers
            const rough = maxVal / 5;
            if (rough <= 1) return 1;
            if (rough <= 2) return 2;
            if (rough <= 5) return 5;
            if (rough <= 10) return 10;
            if (rough <= 20) return 20;
            if (rough <= 50) return 50;
            return 100;
        }

        // ============================================
        // STEP 10g: Animation loop
        // ============================================
        function animate() {
            if (isAnimating) {
                animIndex += 2;  // animate 2 points per frame for speed
                if (animIndex >= flightPath.length) {
                    animIndex = flightPath.length;
                    isAnimating = false;
                }
            }

            drawScene();
            requestAnimationFrame(animate);
        }

        // ============================================
        // STEP 10h: Start everything!
        // ============================================
        updateLabels();
        drawScene();
        requestAnimationFrame(animate);
```

**What each section does:**

**10a - Get references:** `document.getElementById` finds HTML elements by their `id` so JavaScript can read and change them. It's like giving JavaScript the TV remote so it can change what's on screen.

**10b - Update labels:** Every time a slider moves, this updates the little number badge next to it so you can see the exact value.

**10c - Talk to Python:** `fetch("/api/throw", ...)` sends the slider values to our Python backend and gets the flight path back. `async/await` means "wait for the answer before continuing." There's also a fallback that computes locally if the server isn't running.

**10d - Draw the scene:** Uses the canvas to draw:
- A sky gradient (blue fading to green)
- White fluffy clouds
- A yellow sun with rays
- Green grass at the bottom
- A stick figure thrower whose arm points at the throwing angle
- Distance markers along the ground

**10e - Draw the flight path:**
- Scales the physics coordinates to fit the canvas (the ball might travel 100 meters, but the canvas is only 600 pixels!)
- Draws a rainbow trail that changes color along the path
- Draws the ball as an orange sphere with a shiny highlight and a shadow on the ground
- When the animation is done, plants a little flag at the landing spot with the distance

**10f - Helper functions:**
- `drawCloud` -- Draws a cloud using overlapping circles
- `drawThrower` -- Draws a stick figure with arms, legs, a head, and a face. The throwing arm rotates to match the angle!
- `niceInterval` -- Picks clean round numbers for the distance markers (like 5, 10, 20, 50)

**10g - Animation loop:** `requestAnimationFrame` calls our drawing function ~60 times per second, creating smooth animation. Each frame reveals a few more points of the flight path, so you see the ball fly through the air.

**10h - Start everything:** Sets the initial labels, draws the scene, and begins the animation loop.

---

## Part 5: Run Your App!

### Step 11: Start the Server

Open the terminal in Cursor (`` Ctrl + ` `` if it's not already open). Make sure your venv is activated -- you should see `(venv)` at the start of your prompt. If not, activate it:

```bash
source venv/bin/activate
```

Now start the app:

```bash
python3 app.py
```

You should see something like:

```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

Open your web browser (Safari, Chrome, Firefox -- any of them) and go to:

```
http://127.0.0.1:5000
```

**You should see your colorful ball-throwing app!**

---

### Step 12: Play With It!

Try these experiments:

1. **Set angle to 45 degrees, no air resistance** -- This is the angle that gives the LONGEST throw! Try 30 and 60 -- they give the same distance. Why? (Hint: sin(30) = cos(60))
2. **Crank up the force to 200 N** -- Watch the ball fly super far! You're throwing like a superhero!
3. **Set air resistance to 0.3** -- Now the ball doesn't go as far. Real baseballs have air resistance! Notice the path isn't a perfect curve anymore -- it's lopsided.
4. **Make the ball really heavy (10 kg)** -- Like throwing a bowling ball! Even with lots of force it doesn't go far. But try it with no air resistance -- heavy balls go the same distance as light ones!
5. **Change gravity to 1.6 (Moon!)** -- On the Moon, gravity is much weaker. The ball goes WAY higher and farther!
6. **Change gravity to 24.8 (Jupiter!)** -- On Jupiter, gravity is super strong. The ball barely goes anywhere!
7. **Try to throw exactly 100 meters** -- Can you find the right combination of settings?

### To Stop the Server

Go back to Terminal and press `Ctrl + C` (hold Control and press C).

---

## Part 6: How It All Works Together

Here's what happens every time you press THROW:

```
YOU press the THROW button
        |
        v
JAVASCRIPT reads all the slider values
        |
        v
JAVASCRIPT sends the values to PYTHON (via fetch)
        |
        v
PYTHON runs the simulation step-by-step (simulate function)
        |
        v
PYTHON sends back the flight path + stats as JSON
        |
        v
JAVASCRIPT updates the numbers on screen
        |
        v
JAVASCRIPT animates the ball flying on the canvas
        |
        v
YOU see the ball fly and land!
```

This is called the **client-server model**:
- **Client** = your web browser (the frontend, JavaScript)
- **Server** = Python running on your computer (the backend, Flask)

---

## Bonus: Fun Things to Try Next!

### Change the ball color
In the JavaScript, find the `ballGrad` section and change `"#FF5722"` to:
- `"#2196F3"` for a blue ball
- `"#4CAF50"` for a green ball
- `"#FFD600"` for a golden ball

### Add a sound effect
After the `throwBtn.addEventListener` line, you could add a simple visual effect -- try changing the button text briefly:
```javascript
throwBtn.textContent = "WHOOSH!";
setTimeout(() => { throwBtn.textContent = "THROW!"; }, 500);
```

### Outer space throw
Set gravity to `0.1` and air resistance to `0` -- the ball will fly for thousands of meters in almost a straight line!

### Maximum distance challenge
Keep all settings at default but only change the angle. What angle gives the maximum distance? (Spoiler: it's 45 degrees -- but only with no air resistance! With air, it's a bit lower.)

### Compare planets
Try these gravity values and see how far the same throw goes:
- Moon: `1.6`
- Mars: `3.7`
- Earth: `9.8`
- Jupiter: `24.8`

---

## Quick Reference: All the Files

### File 1: `ball-throw/app.py`

```python
from flask import Flask, jsonify, render_template, request
import math

app = Flask(__name__)


def simulate(mass_kg, angle_deg, force_n, drag, gravity):
    """Simulate a ball throw and return the flight path."""
    angle_rad = math.radians(angle_deg)

    throw_time = 0.2
    speed = (force_n * throw_time) / mass_kg

    vx = speed * math.cos(angle_rad)
    vy = speed * math.sin(angle_rad)

    x = 0.0
    y = 0.0

    dt = 0.01

    path = [{"x": round(x, 3), "y": round(y, 3)}]

    max_steps = 50000
    for step in range(max_steps):
        total_speed = math.sqrt(vx * vx + vy * vy)

        if total_speed > 0:
            drag_ax = -drag * vx * total_speed / mass_kg
            drag_ay = -drag * vy * total_speed / mass_kg
        else:
            drag_ax = 0
            drag_ay = 0

        ax = drag_ax
        ay = -gravity + drag_ay

        vx = vx + ax * dt
        vy = vy + ay * dt

        x = x + vx * dt
        y = y + vy * dt

        if step % 5 == 0:
            path.append({"x": round(x, 3), "y": round(y, 3)})

        if y < 0 and step > 5:
            y = 0
            path.append({"x": round(x, 3), "y": 0})
            break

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
```

### File 2: `ball-throw/templates/index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ball Throw!</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Comic Sans MS', 'Chalkboard SE', cursive;
            background: linear-gradient(135deg, #E1F5FE, #F3E5F5);
            min-height: 100vh;
            padding: 20px;
        }

        h1 {
            text-align: center;
            color: #E65100;
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        }

        .subtitle {
            text-align: center;
            color: #BF360C;
            font-size: 1.1em;
            margin-bottom: 20px;
        }

        .container {
            display: flex;
            gap: 20px;
            max-width: 1200px;
            margin: 0 auto;
            flex-wrap: wrap;
            justify-content: center;
        }

        .panel {
            background: white;
            border-radius: 20px;
            padding: 25px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }

        .controls-panel {
            flex: 0 0 340px;
        }

        .canvas-panel {
            flex: 1;
            min-width: 500px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        h2 {
            color: #1565C0;
            margin-bottom: 15px;
            font-size: 1.4em;
        }

        .slider-group {
            margin-bottom: 18px;
        }

        .slider-group label {
            display: block;
            color: #4A148C;
            font-weight: bold;
            margin-bottom: 5px;
            font-size: 1.0em;
        }

        .slider-group input[type="range"] {
            width: 100%;
            height: 12px;
            border-radius: 6px;
            background: #BBDEFB;
            outline: none;
            -webkit-appearance: none;
            appearance: none;
        }

        .slider-group input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            background: #1565C0;
            cursor: pointer;
            border: 3px solid white;
            box-shadow: 0 2px 6px rgba(0,0,0,0.2);
        }

        .slider-value {
            display: inline-block;
            background: #1565C0;
            color: white;
            padding: 2px 10px;
            border-radius: 10px;
            font-weight: bold;
            font-size: 0.9em;
            margin-top: 5px;
        }

        .throw-btn {
            width: 100%;
            padding: 15px;
            font-size: 1.4em;
            font-family: 'Comic Sans MS', 'Chalkboard SE', cursive;
            font-weight: bold;
            color: white;
            background: linear-gradient(135deg, #FF6D00, #FF9100);
            border: none;
            border-radius: 15px;
            cursor: pointer;
            margin: 15px 0;
            box-shadow: 0 4px 10px rgba(255,109,0,0.3);
            transition: transform 0.1s;
        }

        .throw-btn:hover {
            transform: scale(1.05);
        }

        .throw-btn:active {
            transform: scale(0.95);
        }

        .results {
            background: #FFF3E0;
            border-radius: 15px;
            padding: 15px;
            margin-top: 10px;
        }

        .results h3 {
            color: #E65100;
            margin-bottom: 10px;
        }

        .result-row {
            display: flex;
            justify-content: space-between;
            padding: 4px 0;
            border-bottom: 1px dashed #FFE0B2;
            color: #BF360C;
            font-size: 0.95em;
        }

        .result-row:last-child {
            border-bottom: none;
        }

        .result-value {
            font-weight: bold;
        }

        canvas {
            border-radius: 15px;
            border: 3px solid #E0E0E0;
            background: #E8F5E9;
        }

        .formula-note {
            text-align: center;
            color: #999;
            font-size: 0.8em;
            margin-top: 8px;
        }
    </style>
</head>
<body>
    <h1>Ball Throw!</h1>
    <p class="subtitle">How far can you throw? Change the settings and find out!</p>

    <div class="container">
        <div class="panel controls-panel">
            <h2>Controls</h2>

            <div class="slider-group">
                <label>Throwing Angle: <span class="slider-value" id="angle-val">45°</span></label>
                <input type="range" id="angle" min="1" max="89" step="1" value="45">
            </div>

            <div class="slider-group">
                <label>Throw Force: <span class="slider-value" id="force-val">50 N</span></label>
                <input type="range" id="force" min="1" max="200" step="1" value="50">
            </div>

            <div class="slider-group">
                <label>Ball Weight: <span class="slider-value" id="mass-val">0.5 kg</span></label>
                <input type="range" id="mass" min="0.1" max="10" step="0.1" value="0.5">
            </div>

            <div class="slider-group">
                <label>Air Resistance: <span class="slider-value" id="drag-val">0.00</span></label>
                <input type="range" id="drag" min="0" max="0.5" step="0.01" value="0">
            </div>

            <div class="slider-group">
                <label>Gravity: <span class="slider-value" id="gravity-val">9.8 m/s²</span></label>
                <input type="range" id="gravity" min="0.1" max="30" step="0.1" value="9.8">
            </div>

            <button class="throw-btn" id="throw-btn">THROW!</button>

            <div class="results">
                <h3>Results</h3>
                <div class="result-row">
                    <span>Distance:</span>
                    <span class="result-value" id="r-distance">-- m</span>
                </div>
                <div class="result-row">
                    <span>Max Height:</span>
                    <span class="result-value" id="r-height">-- m</span>
                </div>
                <div class="result-row">
                    <span>Flight Time:</span>
                    <span class="result-value" id="r-time">-- s</span>
                </div>
                <div class="result-row">
                    <span>Launch Speed:</span>
                    <span class="result-value" id="r-speed">-- m/s</span>
                </div>
            </div>
        </div>

        <div class="panel canvas-panel">
            <h2>Watch It Fly!</h2>
            <canvas id="scene" width="600" height="400"></canvas>
            <p class="formula-note">Distance depends on angle, force, weight, air resistance, and gravity!</p>
        </div>
    </div>

    <script>
        const angleSlider = document.getElementById("angle");
        const forceSlider = document.getElementById("force");
        const massSlider = document.getElementById("mass");
        const dragSlider = document.getElementById("drag");
        const gravitySlider = document.getElementById("gravity");

        const angleVal = document.getElementById("angle-val");
        const forceVal = document.getElementById("force-val");
        const massVal = document.getElementById("mass-val");
        const dragVal = document.getElementById("drag-val");
        const gravityVal = document.getElementById("gravity-val");

        const throwBtn = document.getElementById("throw-btn");
        const canvas = document.getElementById("scene");
        const ctx = canvas.getContext("2d");

        let flightPath = [];
        let animIndex = 0;
        let isAnimating = false;
        let resultData = null;

        function updateLabels() {
            angleVal.textContent = angleSlider.value + "\u00B0";
            forceVal.textContent = forceSlider.value + " N";
            massVal.textContent = parseFloat(massSlider.value).toFixed(1) + " kg";
            dragVal.textContent = parseFloat(dragSlider.value).toFixed(2);
            gravityVal.textContent = parseFloat(gravitySlider.value).toFixed(1) + " m/s\u00B2";
        }

        angleSlider.addEventListener("input", updateLabels);
        forceSlider.addEventListener("input", updateLabels);
        massSlider.addEventListener("input", updateLabels);
        dragSlider.addEventListener("input", updateLabels);
        gravitySlider.addEventListener("input", updateLabels);

        async function doThrow() {
            const mass = parseFloat(massSlider.value);
            const angle = parseFloat(angleSlider.value);
            const force = parseFloat(forceSlider.value);
            const drag = parseFloat(dragSlider.value);
            const gravity = parseFloat(gravitySlider.value);

            let data;
            try {
                const response = await fetch("/api/throw", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ mass, angle, force, drag, gravity })
                });
                data = await response.json();
            } catch (e) {
                const throwTime = 0.2;
                const speed = (force * throwTime) / mass;
                const rad = angle * Math.PI / 180;
                let vx = speed * Math.cos(rad);
                let vy = speed * Math.sin(rad);
                let x = 0, y = 0;
                const dt = 0.01;
                const path = [{ x: 0, y: 0 }];

                for (let step = 0; step < 50000; step++) {
                    const totalSpeed = Math.sqrt(vx * vx + vy * vy);
                    let dax = 0, day = 0;
                    if (totalSpeed > 0) {
                        dax = -drag * vx * totalSpeed / mass;
                        day = -drag * vy * totalSpeed / mass;
                    }
                    vx += dax * dt;
                    vy += (-gravity + day) * dt;
                    x += vx * dt;
                    y += vy * dt;

                    if (step % 5 === 0) {
                        path.push({ x: +x.toFixed(3), y: +y.toFixed(3) });
                    }
                    if (y < 0 && step > 5) {
                        y = 0;
                        path.push({ x: +x.toFixed(3), y: 0 });
                        data = {
                            path: path,
                            distance: +x.toFixed(2),
                            max_height: +Math.max(...path.map(p => p.y)).toFixed(2),
                            flight_time: +(step * dt).toFixed(2),
                            initial_speed: +speed.toFixed(2)
                        };
                        break;
                    }
                }
                if (!data) {
                    data = { path: path, distance: +x.toFixed(2), max_height: 0, flight_time: 0, initial_speed: +speed.toFixed(2) };
                }
            }

            resultData = data;
            flightPath = data.path;
            animIndex = 0;
            isAnimating = true;

            document.getElementById("r-distance").textContent = data.distance.toFixed(1) + " m";
            document.getElementById("r-height").textContent = data.max_height.toFixed(1) + " m";
            document.getElementById("r-time").textContent = data.flight_time.toFixed(2) + " s";
            document.getElementById("r-speed").textContent = data.initial_speed.toFixed(1) + " m/s";
        }

        throwBtn.addEventListener("click", doThrow);

        function drawScene() {
            const W = canvas.width;
            const H = canvas.height;

            ctx.clearRect(0, 0, W, H);

            const skyGrad = ctx.createLinearGradient(0, 0, 0, H);
            skyGrad.addColorStop(0, "#64B5F6");
            skyGrad.addColorStop(0.7, "#BBDEFB");
            skyGrad.addColorStop(1, "#E8F5E9");
            ctx.fillStyle = skyGrad;
            ctx.fillRect(0, 0, W, H);

            ctx.fillStyle = "rgba(255,255,255,0.8)";
            drawCloud(100, 50, 40);
            drawCloud(300, 80, 30);
            drawCloud(480, 40, 35);

            ctx.fillStyle = "#FFD600";
            ctx.beginPath();
            ctx.arc(W - 60, 50, 30, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#FFD600";
            ctx.lineWidth = 2;
            for (let i = 0; i < 8; i++) {
                const a = (i / 8) * Math.PI * 2;
                ctx.beginPath();
                ctx.moveTo(W - 60 + Math.cos(a) * 35, 50 + Math.sin(a) * 35);
                ctx.lineTo(W - 60 + Math.cos(a) * 48, 50 + Math.sin(a) * 48);
                ctx.stroke();
            }

            const groundY = H - 60;

            ctx.fillStyle = "#4CAF50";
            ctx.fillRect(0, groundY, W, H - groundY);
            ctx.strokeStyle = "#388E3C";
            ctx.lineWidth = 2;
            for (let x = 0; x < W; x += 10) {
                ctx.beginPath();
                ctx.moveTo(x, groundY);
                ctx.lineTo(x + 3, groundY - 8);
                ctx.stroke();
            }

            const throwerX = 40;
            const throwerY = groundY;
            const throwAngle = parseFloat(angleSlider.value);
            drawThrower(throwerX, throwerY, throwAngle);

            if (flightPath.length > 1) {
                const maxX = Math.max(...flightPath.map(p => p.x), 1);
                const maxY = Math.max(...flightPath.map(p => p.y), 1);
                const drawAreaW = W - 100;
                const drawAreaH = groundY - 40;
                const scaleX = drawAreaW / maxX;
                const scaleY = drawAreaH / maxY;
                const scale = Math.min(scaleX, scaleY);

                const offsetX = 60;
                const offsetY = groundY;

                const pointsToDraw = isAnimating ? animIndex : flightPath.length;

                for (let i = 1; i < pointsToDraw && i < flightPath.length; i++) {
                    const prev = flightPath[i - 1];
                    const curr = flightPath[i];
                    const px = offsetX + prev.x * scale;
                    const py = offsetY - prev.y * scale;
                    const cx = offsetX + curr.x * scale;
                    const cy = offsetY - curr.y * scale;

                    const hue = (i / flightPath.length) * 300;
                    ctx.strokeStyle = "hsl(" + hue + ", 80%, 55%)";
                    ctx.lineWidth = 3;
                    ctx.beginPath();
                    ctx.moveTo(px, py);
                    ctx.lineTo(cx, cy);
                    ctx.stroke();
                }

                if (pointsToDraw > 0 && pointsToDraw <= flightPath.length) {
                    const ballIdx = Math.min(pointsToDraw - 1, flightPath.length - 1);
                    const ball = flightPath[ballIdx];
                    const bx = offsetX + ball.x * scale;
                    const by = offsetY - ball.y * scale;

                    ctx.fillStyle = "rgba(0,0,0,0.15)";
                    ctx.beginPath();
                    ctx.ellipse(bx, groundY + 3, 10, 4, 0, 0, Math.PI * 2);
                    ctx.fill();

                    const ballGrad = ctx.createRadialGradient(bx - 3, by - 3, 2, bx, by, 12);
                    ballGrad.addColorStop(0, "#FF5722");
                    ballGrad.addColorStop(0.7, "#D84315");
                    ballGrad.addColorStop(1, "#BF360C");
                    ctx.fillStyle = ballGrad;
                    ctx.beginPath();
                    ctx.arc(bx, by, 10, 0, Math.PI * 2);
                    ctx.fill();

                    ctx.fillStyle = "rgba(255,255,255,0.4)";
                    ctx.beginPath();
                    ctx.arc(bx - 3, by - 3, 4, 0, Math.PI * 2);
                    ctx.fill();
                }

                if (!isAnimating && flightPath.length > 1 && resultData) {
                    const lastPt = flightPath[flightPath.length - 1];
                    const flagX = offsetX + lastPt.x * scale;
                    const flagY = groundY;

                    ctx.strokeStyle = "#333";
                    ctx.lineWidth = 2;
                    ctx.beginPath();
                    ctx.moveTo(flagX, flagY);
                    ctx.lineTo(flagX, flagY - 40);
                    ctx.stroke();

                    ctx.fillStyle = "#FF6D00";
                    ctx.beginPath();
                    ctx.moveTo(flagX, flagY - 40);
                    ctx.lineTo(flagX + 25, flagY - 33);
                    ctx.lineTo(flagX, flagY - 26);
                    ctx.closePath();
                    ctx.fill();

                    ctx.fillStyle = "#BF360C";
                    ctx.font = "bold 16px 'Comic Sans MS', cursive";
                    ctx.textAlign = "center";
                    ctx.fillText(resultData.distance.toFixed(1) + " m", flagX, flagY - 45);
                    ctx.textAlign = "left";
                }

                const interval = niceInterval(maxX);
                ctx.fillStyle = "#666";
                ctx.font = "11px 'Comic Sans MS', cursive";
                ctx.textAlign = "center";
                for (let d = 0; d <= maxX; d += interval) {
                    const mx = offsetX + d * scale;
                    ctx.fillText(d.toFixed(0) + "m", mx, groundY + 25);
                    ctx.strokeStyle = "#999";
                    ctx.lineWidth = 1;
                    ctx.beginPath();
                    ctx.moveTo(mx, groundY);
                    ctx.lineTo(mx, groundY + 5);
                    ctx.stroke();
                }
                ctx.textAlign = "left";
            }
        }

        function drawCloud(x, y, size) {
            ctx.beginPath();
            ctx.arc(x, y, size * 0.5, 0, Math.PI * 2);
            ctx.arc(x + size * 0.4, y - size * 0.2, size * 0.4, 0, Math.PI * 2);
            ctx.arc(x + size * 0.8, y, size * 0.45, 0, Math.PI * 2);
            ctx.arc(x + size * 0.4, y + size * 0.15, size * 0.35, 0, Math.PI * 2);
            ctx.fill();
        }

        function drawThrower(x, y, angleDeg) {
            const armAngle = -angleDeg * Math.PI / 180;

            ctx.strokeStyle = "#5D4037";
            ctx.lineWidth = 3;

            ctx.beginPath();
            ctx.moveTo(x, y);
            ctx.lineTo(x - 8, y - 20);
            ctx.lineTo(x, y - 40);
            ctx.stroke();
            ctx.beginPath();
            ctx.moveTo(x, y);
            ctx.lineTo(x + 8, y - 20);
            ctx.lineTo(x, y - 40);
            ctx.stroke();

            ctx.beginPath();
            ctx.moveTo(x, y - 40);
            ctx.lineTo(x, y - 65);
            ctx.stroke();

            ctx.fillStyle = "#FFCC80";
            ctx.beginPath();
            ctx.arc(x, y - 75, 10, 0, Math.PI * 2);
            ctx.fill();
            ctx.strokeStyle = "#5D4037";
            ctx.lineWidth = 2;
            ctx.stroke();

            ctx.fillStyle = "#333";
            ctx.beginPath();
            ctx.arc(x + 3, y - 77, 1.5, 0, Math.PI * 2);
            ctx.fill();

            ctx.strokeStyle = "#333";
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.arc(x + 2, y - 73, 4, 0, Math.PI * 0.8);
            ctx.stroke();

            ctx.strokeStyle = "#5D4037";
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(x, y - 58);
            ctx.lineTo(x + Math.cos(armAngle) * 22, y - 58 + Math.sin(armAngle) * 22);
            ctx.stroke();

            ctx.beginPath();
            ctx.moveTo(x, y - 58);
            ctx.lineTo(x - 12, y - 48);
            ctx.stroke();
        }

        function niceInterval(maxVal) {
            const rough = maxVal / 5;
            if (rough <= 1) return 1;
            if (rough <= 2) return 2;
            if (rough <= 5) return 5;
            if (rough <= 10) return 10;
            if (rough <= 20) return 20;
            if (rough <= 50) return 50;
            return 100;
        }

        function animate() {
            if (isAnimating) {
                animIndex += 2;
                if (animIndex >= flightPath.length) {
                    animIndex = flightPath.length;
                    isAnimating = false;
                }
            }

            drawScene();
            requestAnimationFrame(animate);
        }

        updateLabels();
        drawScene();
        requestAnimationFrame(animate);
    </script>
</body>
</html>
```

---

## Part 7: Writing a Test for Your App

Now that your app works, let's make sure it **keeps** working! A **test** is a small program that checks your code automatically. Instead of manually pressing THROW and checking numbers, a test runs the simulation for you and says "PASS" or "FAIL."

Professional developers write tests for everything -- it catches bugs before users ever see them.

---

### Step 13: Install pytest

**What is pytest?** It's a Python tool that makes writing and running tests easy. It finds your test files, runs them, and tells you what passed or failed.

With your venv activated (you should see `(venv)` in your prompt), type:

```bash
pip install pytest
```

---

### Step 14: Create the Test File

Create a new file called `test_app.py` in your project's root folder (the same folder where `app.py` lives -- **not** inside `templates` or `venv`).

Your folder structure now looks like this:

```
ball-throw/
    app.py          <-- your backend code
    test_app.py     <-- NEW! your tests
    venv/
    templates/
```

---

### Step 15: Write the Tests

Type this code into `test_app.py`. We'll explain every part below:

```python
from app import simulate, app


def test_45_degrees_no_drag():
    """A ball thrown at 45 degrees with no air resistance should travel the farthest."""
    result_45 = simulate(0.5, 45, 50, 0, 9.8)
    result_30 = simulate(0.5, 30, 50, 0, 9.8)
    result_60 = simulate(0.5, 60, 50, 0, 9.8)
    assert result_45["distance"] >= result_30["distance"]
    assert result_45["distance"] >= result_60["distance"]


def test_ball_lands_on_ground():
    """The ball's path should end at y=0 (ground level)."""
    result = simulate(0.5, 45, 50, 0, 9.8)
    last_point = result["path"][-1]
    assert last_point["y"] == 0


def test_more_force_means_farther():
    """Throwing harder should make the ball go farther."""
    weak = simulate(0.5, 45, 20, 0, 9.8)
    strong = simulate(0.5, 45, 100, 0, 9.8)
    assert strong["distance"] > weak["distance"]


def test_air_resistance_reduces_distance():
    """Air resistance should make the ball travel less far."""
    no_drag = simulate(0.5, 45, 50, 0, 9.8)
    with_drag = simulate(0.5, 45, 50, 0.3, 9.8)
    assert no_drag["distance"] > with_drag["distance"]


def test_moon_gravity():
    """On the Moon (gravity=1.6), the ball should go much farther."""
    earth = simulate(0.5, 45, 50, 0, 9.8)
    moon = simulate(0.5, 45, 50, 0, 1.6)
    assert moon["distance"] > earth["distance"] * 3


def test_api_endpoint():
    """Test that the /api/throw endpoint returns correct JSON."""
    client = app.test_client()
    response = client.post("/api/throw", json={
        "mass": 0.5,
        "angle": 45,
        "force": 50,
        "drag": 0,
        "gravity": 9.8
    })
    assert response.status_code == 200
    data = response.get_json()
    assert "distance" in data
    assert "max_height" in data
    assert "flight_time" in data
    assert "path" in data
    assert data["distance"] > 0
```

### Line-by-line explanation:

**Line 1:** `from app import simulate, app`
> This loads the `simulate` function and the Flask `app` from your `app.py` file so we can test them directly.

**Lines 4-9:** `def test_45_degrees_no_drag():`
> This is a **test function**. pytest automatically finds any function whose name starts with `test_`. Inside, we:
> - Run the simulation at three different angles (30, 45, and 60 degrees)
> - Use `assert` to check that 45 degrees gives the longest distance. `assert` means "make sure this is true." If it's not, the test fails!

**Lines 12-15:** `def test_ball_lands_on_ground():`
> The ball should always end at ground level (y=0). We check the last point in the path.

**Lines 18-21:** `def test_more_force_means_farther():`
> A stronger throw should send the ball farther. We compare a 20 N throw vs. a 100 N throw.

**Lines 24-27:** `def test_air_resistance_reduces_distance():`
> Air resistance should always reduce the distance. We compare no drag vs. drag of 0.3.

**Lines 30-33:** `def test_moon_gravity():`
> The Moon has about 1/6th Earth's gravity, so the ball should go at least 3x farther. This is a fun physics fact!

**Lines 36-48:** `def test_api_endpoint():`
> This tests the **web endpoint** (the `/api/throw` URL). Flask has a built-in test client that pretends to be a web browser:
> - `app.test_client()` creates a fake browser
> - `.post("/api/throw", json={...})` sends data just like the real JavaScript does
> - We check the response status is `200` (meaning "OK") and that the JSON has all the right fields

---

### Step 16: Run the Tests

In your terminal (with venv activated), type:

```bash
pytest test_app.py -v
```

> **What this does:** `pytest` finds and runs all the `test_` functions. The `-v` flag means "verbose" -- it shows you each test name and whether it passed or failed.

You should see output like this:

```
test_app.py::test_45_degrees_no_drag PASSED
test_app.py::test_ball_lands_on_ground PASSED
test_app.py::test_more_force_means_farther PASSED
test_app.py::test_air_resistance_reduces_distance PASSED
test_app.py::test_moon_gravity PASSED
test_app.py::test_api_endpoint PASSED

=============== 6 passed ===============
```

All green! If any test shows **FAILED**, pytest will tell you exactly which `assert` line failed and what the actual values were, so you can track down the bug.

---

### Step 17: Break Something On Purpose!

This is the best part -- let's see what a failing test looks like.

1. Open `app.py`
2. Find the line `ay = -gravity + drag_ay` and change it to `ay = gravity + drag_ay` (remove the minus sign -- now gravity pushes UP!)
3. Save the file
4. Run the tests again: `pytest test_app.py -v`

You should see failures! The ball flies up and never comes back down. The tests caught the bug.

Now change it back to `ay = -gravity + drag_ay` and run the tests again to make sure everything passes. This is exactly how developers use tests -- make a change, run the tests, and make sure nothing broke.

---

**Congratulations!** You've built a ball-throwing simulator! You learned Python, Flask, HTML, CSS, JavaScript, canvas animation, projectile physics, and air resistance. That's a lot!
