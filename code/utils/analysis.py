import json
from pathlib import Path
import math
from datetime import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from tools.vocab import load_vocab
from tools.test import load_test_sessions

# =============== Helpers ===============

_vocab = load_vocab()

def get_fresh_vocab():
    """
    Reload vocabulary data from file to ensure we have the latest data.
    """
    return load_vocab()

def get_basic_stats():
    """
    Get basic statistics and create a combined plotly visualization.
    
    Returns:
        plotly.graph_objects.Figure or None: Combined stats visualization, or None if error/no plotly
    """
    vocab = get_fresh_vocab()
    test_sessions = load_test_sessions()
    
    # Calculate stats
    total_words = len(vocab) if vocab else 0
    lifetime_tests = len(test_sessions) if test_sessions else 0
    
    last_test_date = None
    if test_sessions:
        sorted_sessions = sorted(test_sessions, key=lambda x: x['date'], reverse=True)
        last_test_date = sorted_sessions[0]['date']
    
    # Format last test date
    formatted_date = "Never"
    if last_test_date:
        try:
            from datetime import datetime
            try:
                last_date = datetime.strptime(last_test_date, "%Y-%m-%d %H:%M:%S")
                formatted_date = last_date.strftime("%m/%d")
            except ValueError:
                try:
                    last_date = datetime.strptime(last_test_date, "%m-%d-%y %H:%M:%S")
                    formatted_date = last_date.strftime("%m/%d")
                except ValueError:
                    formatted_date = last_test_date[:10]
        except ImportError:
            formatted_date = last_test_date[:10]
    
    try:
        import plotly.graph_objects as go
        
        # Create a simple metric-style display
        fig = go.Figure()
        
        # Add invisible scatter to create the layout
        fig.add_trace(go.Scatter(
            x=[0, 1, 2],
            y=[0, 0, 0],
            mode='markers',
            marker=dict(size=0, opacity=0),
            showlegend=False
        ))
        
        # Add text annotations for each metric (like st.metric)
        fig.add_annotation(
            x=0, y=0,
            text=f"<b>💬 Total Words</b><br><br><span style='font-size:24px; color:#1f77b4'>{total_words:,}</span>",
            showarrow=False,
            font=dict(size=14),
            bgcolor="rgba(240, 248, 255, 0.8)",
            bordercolor="#1f77b4",
            borderwidth=1,
            borderpad=10
        )
        
        fig.add_annotation(
            x=1, y=0,
            text=f"<b>🧠 Lifetime Tests</b><br><br><span style='font-size:24px; color:#e74c3c'>{lifetime_tests}</span>",
            showarrow=False,
            font=dict(size=14),
            bgcolor="rgba(255, 245, 245, 0.8)",
            bordercolor="#e74c3c",
            borderwidth=1,
            borderpad=10
        )
        
        fig.add_annotation(
            x=2, y=0,
            text=f"<b>📅 Last Test</b><br><br><span style='font-size:24px; color:#27ae60'>{formatted_date}</span>",
            showarrow=False,
            font=dict(size=14),
            bgcolor="rgba(245, 255, 245, 0.8)",
            bordercolor="#27ae60",
            borderwidth=1,
            borderpad=10
        )
        # Clean layout
        fig.update_layout(
            xaxis=dict(showgrid=False, showticklabels=False, zeroline=False, range=[-0.5, 2.5]),
            yaxis=dict(showgrid=False, showticklabels=False, zeroline=False, range=[-0.5, 0.5]),
            height=120,
            margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False
        )
        
        return fig

    except Exception as e:
        return None

# =============== Test Sessions ===============

def get_test_session_history(limit=10):
    """Get recent test session history."""
    sessions = load_test_sessions()
    if not sessions:
        return None
        
    recent_sessions = sessions[-limit:] if limit else sessions

    return recent_sessions
    

def return_formatted_test_session_history(limit=10):
    sessions = get_test_session_history(limit)
    if not sessions:
        return "No test sessions found."

    result = f"Recent Test Sessions (showing last {len(sessions)}):\n"
    for session in sessions:
        result += f"\nDate: {session['date']}\n"
        result += f"Score: {session['score']:.1f}% ({session['correct']}/{session['total']})\n"
    
    return result


def determine_smart_window(all_sessions, current_date):
    """
    Intelligent window selection based on session density and recency.
    Works backwards from current date, finding the smallest window that captures the activity.
    """
    from datetime import timedelta
    
    # Get sessions in different time windows
    sessions_3d = [s for s in all_sessions if s['datetime'] >= current_date - timedelta(days=3)]
    sessions_7d = [s for s in all_sessions if s['datetime'] >= current_date - timedelta(days=7)]
    sessions_10d = [s for s in all_sessions if s['datetime'] >= current_date - timedelta(days=10)]
    sessions_14d = [s for s in all_sessions if s['datetime'] >= current_date - timedelta(days=14)]
    
    # If we have any sessions in last 3 days, show 3 days
    if len(sessions_3d) >= 1:
        return 3
    
    # If we have sessions in last 7 days, show 7 days  
    if len(sessions_7d) >= 1:
        return 7
    
    # If we have sessions in last 10 days, show 10 days
    if len(sessions_10d) >= 1:
        return 10
    
    # Default to 14 days
    return 14    


def graph_recent_test_sessions(days_back=14, max_tests=10):
    """
    Create test session graph with smart bar width scaling.
    
    - Fixed time window (7, 10, or 14 days based on data density)
    - Each day has fixed width on x-axis
    - Multiple tests per day get proportionally thinner bars
    """
    from datetime import datetime, timedelta
    
    # Get all sessions
    all_sessions = load_test_sessions()
    if not all_sessions:
        return None
    
    # Convert date strings to datetime objects for easier manipulation
    for session in all_sessions:
        try:
            session['datetime'] = datetime.strptime(session['date'], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            # Try alternative format
            session['datetime'] = datetime.strptime(session['date'], "%m-%d-%y %H:%M:%S")
    
    # Sort by date
    all_sessions.sort(key=lambda x: x['datetime'])
    
    # # Use the latest date in the data as "current date"
    # if all_sessions:
    #     latest_date = max(session['datetime'] for session in all_sessions)
    #     current_date = latest_date
    # else:
    #     current_date = datetime.now()
    current_date = datetime.now()
    
    # Get sessions within the time window
    cutoff_date = current_date - timedelta(days=days_back)
    window_days = determine_smart_window(all_sessions, current_date)
    
    # Recalculate window with optimal size
    cutoff_date = current_date - timedelta(days=window_days)
    window_sessions = [s for s in all_sessions if s['datetime'] >= cutoff_date]
    
    # Group sessions by day
    sessions_by_day = {}
    for session in window_sessions:
        day_key = session['datetime'].strftime("%Y-%m-%d")
        if day_key not in sessions_by_day:
            sessions_by_day[day_key] = []
        sessions_by_day[day_key].append(session)
    
    # Create full date range for consistent x-axis
    date_range = []
    for i in range(window_days):
        date = current_date - timedelta(days=window_days - 1 - i)
        date_range.append(date)
    
    # Prepare data for plotting with smart bar widths
    x_positions = []
    y_scores = []
    bar_widths = []
    colors = []
    hover_texts = []
    custom_data = []
    
    for date in date_range:
        date_str = date.strftime("%Y-%m-%d")
        if date_str in sessions_by_day:
            day_sessions = sessions_by_day[date_str]
            tests_count = len(day_sessions)
            bar_width = 86400000 / tests_count  # You already fixed this
            
            for i, session in enumerate(day_sessions):
                # Position bars within the day slot - center each bar in its time slot
                slot_width = 86400000 / tests_count
                x_offset = i * slot_width + (slot_width / 2)  # Center within the slot
                x_pos = date.timestamp() * 1000 + x_offset - (86400000 / 2)  # Adjust for day centering
                x_positions.append(x_pos)
                y_scores.append(session['score'])
                bar_widths.append(bar_width)
                colors.append(session['score'])
                
                # Create detailed hover text
                hover_text = f"<b>{session['datetime'].strftime('%Y-%m-%d %H:%M')}</b><br>" + \
                        f"Score: {session['score']:.1f}%<br>" + \
                        f"Correct: {session['correct']}/{session['total']}<br>" + \
                        f"Test {i+1} of {tests_count} this day"
                hover_texts.append(hover_text)
                custom_data.append([session['correct'], session['total'], tests_count])
        else:
            # Empty day - add zero-height bar for consistency
            x_pos = date.timestamp() * 1000  # Convert to milliseconds
            x_positions.append(x_pos)
            y_scores.append(0)
            bar_widths.append(86400000)  # Full day width for empty days
            colors.append(0)
            hover_texts.append(f"<b>{date.strftime('%Y-%m-%d')}</b><br>No tests")
            custom_data.append([0, 0, 0])
    
    # Create the bar chart with smart width scaling
    fig = go.Figure(data=[
        go.Bar(
            x=x_positions,
            y=y_scores,
             text=[f"{score:.0f}%" if score > 0 else "" for score in y_scores],
            textposition="inside",  # Center the text on the bar
            textfont=dict(color="white", size=8),  # Smaller white text
            textangle=0,
            width=bar_widths,
            marker=dict(
                color=colors,
                colorscale=[
                    [0, '#f0f0f0'],     # Light gray for empty days
                    [0.01, '#8b0000'],   # Dark red (0%)
                    [0.25, '#d62728'],   # Red (25%)
                    [0.5, '#9467bd'],    # Purple (50%)
                    [0.75, '#1f77b4'],   # Blue (75%)
                    [1, '#000066']       # Darker blue (100%)
                ],
                cmin=0,
                cmax=100,
                line=dict(width=1, color='rgba(0,0,0,0.3)'),
                colorbar=dict(
                    title="Score (%)",
                    thickness=15,
                    len=0.5,
                    x=1.02
                )
            ),
            hovertemplate=hover_texts,
            customdata=custom_data
        )
    ])
    
    # Update layout for beautiful appearance
    fig.update_layout(
        title=dict(
            text=f"Recent Test Sessions ({window_days} days)",
            x=0.5,
            xanchor='center',
            font=dict(size=20, color='#2c3e50')
        ),
        xaxis=dict(
            title="Date",
            tickmode='array',
            tickvals=[d.timestamp() * 1000 for d in date_range],  # Convert to milliseconds
            ticktext=[d.strftime("%m/%d") for d in date_range],
            tickangle=-45,
            tickfont=dict(size=10),
            showgrid=True,
            gridcolor='lightgray',
            gridwidth=0.5
        ),
        yaxis=dict(
            title="Score (%)",
            range=[0, 100],
            tickmode='linear',
            dtick=20,
            showgrid=True,
            gridcolor='lightgray',
            gridwidth=0.5
        ),
        plot_bgcolor='white',
        paper_bgcolor='white',
        height=400,
        width=800,
        margin=dict(l=60, r=60, t=80, b=80),
        showlegend=False,
        bargap=0.1,  # Small gap between days
        # Disable interactive zoom and pan
        dragmode=False,
        modebar=dict(remove=['zoom', 'pan', 'select', 'lasso2d', 'autoScale2d'])
    )
    
    # Add reference lines
    fig.add_hline(y=100, line_dash="dash", line_color="black")
    fig.add_hline(y=80, line_dash="dash", line_color="blue")
    fig.add_hline(y=60, line_dash="dash", line_color="purple")
    
    return fig


# =============== Curve of Forgetting ===============

def calc_curve_of_forgetting_retention_percent(test_history, date_added):
    """
    Calculate retention percentage using Ebbinghaus forgetting curve formula.
    
    The Ebbinghaus forgetting curve follows: R = e^(-t/S)
    where:
    - R = retention (0-1)
    - t = time since learning
    - S = strength parameter (higher = slower forgetting)
    
    Args:
        test_history: List of dicts with 'date' and 'correct' keys
                     or list of (date_string, correct) tuples
        date_added: Date when word was first added (MM-DD-YY format)
    
    Returns:
        float: Retention percentage (0-100)
    """
    if not test_history:
        return 0.0  # No history means no retention
    
    # Convert to standard format if needed
    if isinstance(test_history[0], dict):
        history = [(item['date'], item['correct']) for item in test_history]
    else:
        history = test_history
    
    # Sort by date
    history.sort(key=lambda x: x[0])
    
    # Find the first successful test (when you actually learned it)
    learning_date = None
    for date, correct in history:
        if correct:
            learning_date = date
            break
    
    # If no successful tests, use the first test date as learning date
    if learning_date is None:
        learning_date = history[0][0]
    
    # Use TODAY as the current date for calculation
    current_date = datetime.now().strftime("%m-%d-%y")
    
    # Convert dates to timestamps for calculation
    try:
        learning_timestamp = datetime.strptime(learning_date, "%m-%d-%y").timestamp()
        current_timestamp = datetime.strptime(current_date, "%m-%d-%y").timestamp()
    except ValueError:
        # Try alternative date format
        learning_timestamp = datetime.strptime(learning_date, "%Y-%m-%d").timestamp()
        current_timestamp = datetime.strptime(current_date, "%Y-%m-%d").timestamp()
    
    time_since_learning = current_timestamp - learning_timestamp
    
    # Ebbinghaus parameters
    # S = strength parameter (higher = slower forgetting)
    # Typical values: 1-7 days for vocabulary
    S = 2.0  # days - can be adjusted based on difficulty
    
    # Convert to days
    time_since_learning = time_since_learning / (24 * 3600)
    
    # Calculate retention using Ebbinghaus formula
    retention = math.exp(-time_since_learning / S)
    
    # Convert to retention percentage
    retention_percent = retention * 100
    
    return retention_percent


def get_word_retention_percent(word):
    """
    Get the retention percentage for a specific word.
    
    Args:
        word: The word to analyze
    
    Returns:
        float: Retention percentage (0-100)
    """
    vocab = get_fresh_vocab()  # Get fresh data
    if word not in vocab:
        return None
    
    test_history = vocab[word].get("Test History", [])
    date_added = vocab[word].get("Date Added")
    return calc_curve_of_forgetting_retention_percent(test_history, date_added)


def get_words_by_retention_priority():
    """
    Get words sorted by retention priority (lowest retention first).
    
    Returns:
        list: List of (word, retention_percent) tuples sorted by retention percentage
    """
    vocab = get_fresh_vocab()  # Get fresh data
    word_scores = []
    
    for word in vocab:
        retention_percent = get_word_retention_percent(word)
        if retention_percent is not None:
            word_scores.append((word, retention_percent))
    
    # Sort by retention percentage (lowest first - needs most attention)
    word_scores.sort(key=lambda x: x[1])
    return word_scores


def create_retention_distribution_chart():
    """
    Create a horizontal bar chart showing word distribution across retention buckets.
    
    Returns:
        plotly.graph_objects.Figure: The bar chart figure
    """
    try:

        word_scores = get_words_by_retention_priority()
        
        if not word_scores:
            return None
        
        # Bucket definitions
        buckets = {
            "🔴 Danger (0-25%)": [],
            "🟠 At Risk (25-50%)": [],
            "🟡 Stale (50-75%)": [],
            "🟢 Good (75-100%)": []
        }
        
        # Categorize words
        for word, percent in word_scores:
            if percent <= 25:
                buckets["🔴 Danger (0-25%)"].append((word, percent))
            elif percent <= 50:
                buckets["🟠 At Risk (25-50%)"].append((word, percent))
            elif percent <= 75:
                buckets["🟡 Stale (50-75%)"].append((word, percent))
            else:
                buckets["🟢 Good (75-100%)"].append((word, percent))
        
        # Calculate percentages and prepare data for stacked bar
        total_words = sum(len(words) for words in buckets.values())
        if total_words == 0:
            return None
            
        # Prepare data for stacked bar
        bucket_labels = ["Danger", "At Risk", "Stale", "Good"]
        percentages = []
        colors = ["#FF6B6B", "#FFA500", "#FFD93D", "#6BCF7F"]  # Red, Orange, Yellow, Green
        
        for bucket_name in ["🔴 Danger (0-25%)", "🟠 At Risk (25-50%)", "🟡 Stale (50-75%)", "🟢 Good (75-100%)"]:
            word_count = len(buckets[bucket_name])
            percentage = (word_count / total_words) * 100 if total_words > 0 else 0
            percentages.append(percentage)
        
        # Create the stacked bar chart with clean 3D-like effects and detailed tooltips
        fig = go.Figure(data=[
            go.Bar(
                x=["Retention Rate"],
                y=[percentages[0]],
                name="Danger",
                marker_color=colors[0],
                width=0.3,
                hovertemplate='<b>🔴 Danger (0-25%)</b><br>%{y:.1f}% of words<br><br>' + 
                             '<b>Words:</b><br>' + 
                             '<br>'.join([f"• {word} ({percent:.1f}%)" for word, percent in sorted(buckets["🔴 Danger (0-25%)"], key=lambda x: x[1], reverse=True)[:5]]) +
                             ('<br>...' if len(buckets["🔴 Danger (0-25%)"]) > 5 else '') +
                             '<extra></extra>',
                marker=dict(
                    line=dict(width=1, color='rgba(0,0,0,0.3)')
                )
            ),
            go.Bar(
                x=["Retention Rate"],
                y=[percentages[1]],
                name="At Risk",
                marker_color=colors[1],
                width=0.3,
                hovertemplate='<b>🟠 At Risk (25-50%)</b><br>%{y:.1f}% of words<br><br>' + 
                             '<b>Words:</b><br>' + 
                             '<br>'.join([f"• {word} ({percent:.1f}%)" for word, percent in sorted(buckets["🟠 At Risk (25-50%)"], key=lambda x: x[1], reverse=True)[:5]]) +
                             ('<br>...' if len(buckets["🟠 At Risk (25-50%)"]) > 5 else '') +
                             '<extra></extra>',
                marker=dict(
                    line=dict(width=1, color='rgba(0,0,0,0.3)')
                )
            ),
            go.Bar(
                x=["Retention Rate"],
                y=[percentages[2]],
                name="Stale",
                marker_color=colors[2],
                width=0.3,
                hovertemplate='<b>🟡 Stale (50-75%)</b><br>%{y:.1f}% of words<br><br>' + 
                             '<b>Words:</b><br>' + 
                             '<br>'.join([f"• {word} ({percent:.1f}%)" for word, percent in sorted(buckets["🟡 Stale (50-75%)"], key=lambda x: x[1], reverse=True)[:5]]) +
                             ('<br>...' if len(buckets["🟡 Stale (50-75%)"]) > 5 else '') +
                             '<extra></extra>',
                marker=dict(
                    line=dict(width=1, color='rgba(0,0,0,0.3)')
                )
            ),
            go.Bar(
                x=["Retention Rate"],
                y=[percentages[3]],
                name="Good",
                marker_color=colors[3],
                width=0.3,
                hovertemplate='<b>🟢 Good (75-100%)</b><br>%{y:.1f}% of words<br><br>' + 
                             '<b>Words:</b><br>' + 
                             '<br>'.join([f"• {word} ({percent:.1f}%)" for word, percent in sorted(buckets["🟢 Good (75-100%)"], key=lambda x: x[1], reverse=True)[:5]]) +
                             ('<br>...' if len(buckets["🟢 Good (75-100%)"]) > 5 else '') +
                             '<extra></extra>',
                marker=dict(
                    line=dict(width=1, color='rgba(0,0,0,0.3)')
                )
            )
        ])
        
        fig.update_layout(
            title=dict(
                text="Ebbinghaus Curve of Forgetting",
                x=0.5,
                xanchor='center'
            ),
            barmode='stack',
            height=300,
            width=150,
            showlegend=False,
            margin=dict(l=20, r=80, t=40, b=20),
            xaxis=dict(title="Retention Rate", showticklabels=False, showgrid=False),
            yaxis=dict(title="% of Words", range=[0, 100], showgrid=True, gridcolor='lightgray'),
            plot_bgcolor='white',
            paper_bgcolor='white'
        )
        
        # Add key to the right side of the chart (reversed order)
        key_text = "🟢 Good (75-100%)<br>🟡 Stale (50-75%)<br>🟠 At Risk (25-50%)<br>🔴 Danger (0-25%)"
        fig.add_annotation(
            x=1.3,
            y=0.5,
            xref="paper",
            yref="paper",
            text=key_text,
            showarrow=False,
            font=dict(size=9),
            align="left",
            bgcolor="white",
            bordercolor="lightgray",
            borderwidth=1
        )
        
        return fig
        
    except ImportError:
        return None


def print_retention_graph():
    """
    Print a simple color-coded graph of words by retention percentage.
    """
    word_scores = get_words_by_retention_priority()
    
    if not word_scores:
        print("No words with test history found.")
        return
    
    print("\n📊 VOCABULARY RETENTION CURVE ANALYSIS")
    print("=" * 50)
    
    # Color codes for terminal
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    ORANGE = "\033[33m"
    RED = "\033[91m"
    RESET = "\033[0m"
    
    # Bucket definitions (flipped for retention)
    buckets = {
        "🔴 Danger (0-25%)": [],
        "🟠 At Risk (25-50%)": [],
        "🟡 Stale (50-75%)": [],
        "🟢 Good (75-100%)": []
    }
    
    # Categorize words
    for word, percent in word_scores:
        if percent <= 25:
            buckets["🔴 Danger (0-25%)"].append((word, percent))
        elif percent <= 50:
            buckets["🟠 At Risk (25-50%)"].append((word, percent))
        elif percent <= 75:
            buckets["🟡 Stale (50-75%)"].append((word, percent))
        else:
            buckets["🟢 Good (75-100%)"].append((word, percent))
    
    # Print each bucket
    for bucket_name, words in buckets.items():
        if words:
            print(f"\n{bucket_name}:")
            for word, percent in words:
                print(f"  {word:<15} {percent:5.1f}%")
    
    # Summary
    total_words = len(word_scores)
    print(f"\n📈 SUMMARY: {total_words} words analyzed")
    for bucket_name, words in buckets.items():
        if words:
            count = len(words)
            percentage = (count / total_words) * 100
            print(f"  {bucket_name.split('(')[0].strip()} {count:2d} words ({percentage:4.1f}%)")
    
    print("\n" + "=" * 50)


