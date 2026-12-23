import plotly.express as px

COLORS = [
    "#38BDF8",
    "#34D399",
    "#FBBF24",
    "#F472B6",
    "#A78BFA",
    "#FB7185"
]


def style(fig, height=350):
    fig.update_layout(
        height=height,
        paper_bgcolor="#162235",
        plot_bgcolor="#162235",
        font=dict(color="#F1F5F9"),
        margin=dict(l=35, r=25, t=60, b=35),
        legend_title_text="",
        hovermode="closest"
    )

    fig.update_xaxes(gridcolor="#334155")
    fig.update_yaxes(gridcolor="#334155")

    return fig


def message_distribution(stats):
    fig = px.pie(
        names=["IoT", "AGV"],
        values=[
            stats["iot_messages"],
            stats["agv_messages"]
        ],
        hole=0.65,
        color_discrete_sequence=["#38BDF8", "#FBBF24"]
    )

    fig.update_traces(textinfo="percent+label")

    fig.update_layout(
        annotations=[dict(
            text=str(stats["total_messages"]),
            x=0.5,
            y=0.5,
            font_size=26,
            showarrow=False
        )]
    )

    return style(fig, 320)


def iot_temperature(df):
    return style(px.line(
        df.sort_values("seq"),
        x="seq",
        y="temperature",
        color="device_id",
        title="Temperature Monitoring",
        color_discrete_sequence=COLORS,
        labels={
            "temperature": "Temperature (°C)",
            "seq": "Sequence"
        }
    ))


def iot_vibration(df):
    return style(px.line(
        df.sort_values("seq"),
        x="seq",
        y="vibration",
        color="device_id",
        title="Vibration Monitoring",
        color_discrete_sequence=COLORS,
        labels={"seq": "Sequence"}
    ))


def agv_position(df):
    fig = px.scatter(
        df,
        x="x",
        y="y",
        color="agv_id",
        title="AGV Position Tracking",
        color_discrete_sequence=COLORS
    )

    fig.update_traces(marker=dict(size=7))

    return style(fig, 400)


def agv_speed(df):
    return style(px.line(
        df.sort_values("seq"),
        x="seq",
        y="speed",
        color="agv_id",
        title="AGV Speed",
        color_discrete_sequence=COLORS
    ))


def agv_battery(df):
    return style(px.line(
        df.sort_values("seq"),
        x="seq",
        y="battery",
        color="agv_id",
        title="AGV Battery Level",
        color_discrete_sequence=COLORS
    ))


def compare_kpis(df, metric, title):
    fig = px.bar(
        df,
        x="scenario",
        y=metric,
        color="mode",
        barmode="group",
        text_auto=".2f",
        title=title,
        color_discrete_map={
            "FIFO": "#38BDF8",
            "PRIORITY": "#34D399"
        },
        labels={
            metric: "Jitter (ms)" if metric == "jitter_ms"
            else "Latency (ms)",
            "scenario": "Scenario"
        }
    )

    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_yaxes(range=[0, df[metric].max() * 1.25])

    return style(fig, 360)
