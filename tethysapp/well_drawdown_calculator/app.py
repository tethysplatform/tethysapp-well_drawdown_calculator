from tethys_sdk.components import ComponentBase
from .model import calculate_drawdown
import numpy as np


class App(ComponentBase):
    """
    Tethys app class for Well Drawdown Calculator.
    """

    name = "Well Drawdown Calculator"
    description = ""
    package = "well_drawdown_calculator"  # WARNING: Do not change this value
    index = "home"
    icon = f"{package}/images/icon.png"
    root_url = "well-drawdown-calculator"
    color = "#5f27cd"
    tags = ""
    enable_feedback = False
    feedback_emails = []
    exit_url = "/apps/"
    default_layout = "NavHeader"
    nav_links = "auto"


@App.page
def home(lib):
    # State management for reactive inputs
    max_distance, set_max_distance = lib.hooks.use_state(100)  # Max distance from well (m)
    samples, set_samples = lib.hooks.use_state(100)  # Number of distance samples for plotting
    q, set_q = lib.hooks.use_state(1000)  # Pumping rate (m3/day)
    t, set_t = lib.hooks.use_state(100)   # Transmissivity (m2/day)
    s_exponent, set_s_exponent = lib.hooks.use_state(-3.0)  # Storativity (unitless)
    time, set_time = lib.hooks.use_state(10) # Time (days)
    
    # Convert exponent to actual storativity value
    s_actual = 10 ** s_exponent

    # Create a 2D grid of x and y coordinates (e.g., -500m to 500m)
    x = np.linspace(-max_distance, max_distance, samples)
    y = np.linspace(-max_distance, max_distance, samples)
    X, Y = np.meshgrid(x, y)

    # Calculate radial distance 'r' for every point in the grid
    R = np.sqrt(X**2 + Y**2)

    # Model execution (triggers every time state changes)
    distances = np.linspace(1, max_distance, samples)
    drawdown_line = calculate_drawdown(q, t, s_actual, time, distances)
    drawdown_2d = calculate_drawdown(q, t, s_actual, time, R)

    # 4. Return the layout using Python components
    return lib.tethys.Display(
        lib.m.Grid(
            lib.m.GridCol(span=12)(
                lib.m.Title(order=1)("Well Drawdown Calculator"),
            ),
            # Sidebar for inputs
            lib.m.GridCol(span=12)(
                lib.m.Group(
                    lib.m.Text(size="sm")("Max Distance from Well (m)"),
                    lib.m.Badge(color="yellow")(max_distance),
                ),
                lib.m.Slider(
                    color="yellow",
                    value=max_distance,
                    min=50,
                    max=200,
                    step=5,
                    onChangeEnd=set_max_distance
                ),
                
                lib.m.Group(
                    lib.m.Text(size="sm")("Samples"),
                    lib.m.Badge(color="turquoise")(samples),
                ),
                lib.m.Slider(
                    color="turquoise",
                    value=samples,
                    min=10,
                    max=100,
                    step=5,
                    onChangeEnd=set_samples
                ),


                lib.m.Group(
                    lib.m.Text(size="sm")("Pumping Rate (m³/day)"),
                    lib.m.Badge(color="blue")(q),
                ),
                lib.m.Slider(
                    color="blue",
                    value=q,
                    min=100,
                    max=5000,
                    step=100,
                    onChangeEnd=set_q
                ),
                
                lib.m.Group(
                    lib.m.Text(size="sm")("Transmissivity (m²/day)"),
                    lib.m.Badge(color="green")(t),
                ),
                lib.m.Slider(
                    color="green",
                    min=10,
                    max=1000,
                    value=t,
                    onChangeEnd=set_t
                ),

                lib.m.Group(
                    lib.m.Text(size="sm")("Storativity (log10(S))"),
                    lib.m.Badge(color="purple")(f"{s_exponent:.2f}"),
                ),
                lib.m.Slider(
                    color="purple",
                    min=-5,
                    max=-1,
                    step=0.1, 
                    value=s_exponent, 
                    onChangeEnd=set_s_exponent
                ),

                lib.m.Group(
                    lib.m.Text(size="sm")("Time (days)"),
                    lib.m.Badge(color="orange")(time),
                ),
                lib.m.Slider(
                    color="orange",
                    min=1,
                    max=100,
                    value=time,
                    onChangeEnd=set_time
                ),
            ),
            
            # Line plot of drawdown
            lib.m.GridCol(span=6)(
                lib.pl.Plot(
                    style=lib.Style(width="100%", height="100%"),
                    data=[
                        lib.Props(
                            x=distances.tolist(),
                            y=drawdown_line.tolist(),
                            type="scatter",
                            mode="lines+markers",
                            marker=lib.Props(color="red"),
                        ),
                    ],
                    layout=lib.Props(
                        autosize=True,
                        title=lib.Props(text="Theis Drawdown vs Distance"),
                        xaxis=lib.Props(
                            title=lib.Props(text="Distance from Well (m)"),
                        ),
                        yaxis=lib.Props(
                            title=lib.Props(text="Drawdown (m)"),
                        ),
                    ),
                )
            ),

            # 2D contour plot of drawdown
            lib.m.GridCol(span=6)(
                lib.pl.Plot(
                    style=lib.Style(width="100%", height="100%"),
                    data=[
                        lib.Props(
                            z=drawdown_2d.tolist(),
                            x=x.tolist(),
                            y=y.tolist(),
                            type="heatmap",
                            colorscale="Viridis",
                            reversescale=True,
                        ),
                    ],
                    layout=lib.Props(
                        autosize=True,
                        title=lib.Props(text="Plan View Drawdown Heat Map"),
                        xaxis=lib.Props(
                            title=lib.Props(text="Distance from Well (m)"),
                        ),
                        yaxis=lib.Props(
                            title=lib.Props(text="Drawdown (m)"),
                        ),
                    ),
                )
            )
        )
    )