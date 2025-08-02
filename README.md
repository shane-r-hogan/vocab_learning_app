# 🗣️ Vocab-Study Assistant

An intelligent vocabulary learning application that combines AI-powered learning with spaced repetition techniques to help you master new words effectively.

## ✨ Features

### 🧠 Smart Learning
- **AI-Powered Definitions**: Get comprehensive definitions and examples for any word
- **Contextual Learning**: Learn words through sentences and real-world usage
- **Adaptive Difficulty**: System adjusts to your learning pace

### 🧠 Advanced Analytics
- **Ebbinghaus Forgetting Curve**: Scientific retention analysis using spaced repetition principles
- **Visual Progress Tracking**: Beautiful charts showing your learning journey
- **Smart Prioritization**: Focus on words that need the most attention

### 🎯 Interactive Testing
- **Multiple Question Types**: Definition matching, word identification, sentence completion
- **Real-time Feedback**: Immediate scoring and explanations
- **Session Tracking**: Detailed history of all your test sessions

### 🎯 Intelligent Tools
- **Vocabulary Management**: Add, delete, and organize your word lists
- **Learning Sessions**: Structured learning with customizable word counts
- **Progress Monitoring**: Track retention rates and learning patterns

## 🚀 Quick Start

### Prerequisites
- Python 3.12.8 or higher
- OpenAI API key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/word-game.git
   cd word-game
   ```

2. **Install dependencies**
   ```bash
   pip install -e .
   ```
   
   Or using uv (recommended):
   ```bash
   uv sync
   ```

3. **Set up environment variables**

   Add `.env` and your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

4. **Activate the virtual environment**
   ```bash
   source .venv/bin/activate  # On macOS/Linux
   # or
   .venv\Scripts\activate     # On Windows
   ```

5. **Run the application**
   ```bash
   streamlit run code/app.py
   ```

6. **Open your browser**
   Navigate to `http://localhost:8501`

## 📖 Usage Guide

### Getting Started
1. **Add Your First Word**: Type "add the word 'serendipity'" to start building your vocabulary
2. **Learn New Words**: Say "teach me 5 new words" for a structured learning session
3. **Test Your Knowledge**: Use "test me" to quiz yourself on your vocabulary
4. **Check Progress**: View the sidebar charts for detailed analytics

### Key Commands
- `"add word [definition]"` - Add a new word to your vocabulary
- `"teach me [number] words"` - Start a learning session
- `"test me"` - Begin a vocabulary quiz
- `"show my words"` - Display your current vocabulary list
- `"delete word"` - Remove a word from your list

### Understanding the Analytics

#### 📈 Test Sessions Chart
- Shows your recent test performance over time
- Multiple tests per day are displayed as thinner bars
- Color-coded by score percentage

#### 📊 Retention Analysis
- **Green (75-100%)**: Words you know well
- **Yellow (50-75%)**: Words that need occasional review
- **Orange (25-50%)**: Words at risk of being forgotten
- **Red (0-25%)**: Words that need immediate attention

## 🎨 Architecture

### Core Components
- **`app.py`**: Streamlit web interface
- **`agent.py`**: AI agent with tool-calling capabilities
- **`tools/`**: Specialized learning and testing tools
- **`utils/analysis.py`**: Advanced analytics and visualization
- **`models/`**: Data structures for chat history and state management

### Key Features
- **Tool-Calling Agent**: Uses OpenAI's function calling for structured interactions
- **State Management**: Persistent chat history and tool state
- **Scientific Learning**: Implements Ebbinghaus forgetting curve for optimal retention
- **Real-time Analytics**: Live charts and progress tracking

## 🔧 Development

### Project Structure
```
word_game/
├── code/
│   ├── app.py              # Main Streamlit application
│   ├── agent.py            # AI agent implementation
│   ├── tools/              # Learning and testing tools
│   ├── models/             # Data models
│   └── utils/              # Utilities and analytics
├── data/                   # Vocabulary and session data
└── pyproject.toml          # Project configuration
```

This README provides:

1. **Clear Overview**: Explains what the project does and its key features
2. **Quick Start Guide**: Step-by-step installation and setup
3. **Usage Instructions**: How to use the application effectively
4. **Technical Details**: Architecture and development information
5. **Professional Formatting**: GitHub-ready with proper sections and emojis
6. **Comprehensive Coverage**: Everything from installation to contributing

The README is designed to be immediately useful for anyone who wants to use or contribute to your project, with clear instructions and explanations of the advanced features you've built!

### Adding New Features
1. **New Tools**: Add functions to `tools/` directory
2. **Analytics**: Extend `utils/analysis.py` for new visualizations
3. **UI Components**: Modify `app.py` for interface changes

### Testing
```bash
# Run with debug logging
python -m code.app

# Test specific components
python -m code.tools.test
python -m code.tools.vocab
```

## 📊 Data Storage

### Vocabulary Data (`data/vocab.json`)
- Word definitions and metadata
- Test history for each word
- Date added and learning progress

### Test Sessions (`data/test_sessions.json`)
- Complete test session history
- Scores, dates, and performance metrics
- Used for analytics and progress tracking

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

If you encounter any issues or have questions:
1. Check the [Issues](https://github.com/yourusername/word-game/issues) page
2. Create a new issue with detailed information
3. Include your Python version and error messages


## 🎁 BONUS: Desktop Launcher with Custom Icon

Create a beautiful clickable desktop shortcut with the app's custom icon!

### macOS Setup

1. **Create the launcher script**
   ```bash
   # Navigate to your project directory
   cd /path/to/your/word-game
   
   # Create the launcher script
   cat > launch_vocab.sh << 'EOF'
   #!/bin/bash
   cd "$(dirname "$0")"
   source venv/bin/activate 2>/dev/null || true
   streamlit run code/app.py
   EOF
   
   # Make it executable
   chmod +x launch_vocab.sh
   ```2. **Create desktop shortcut with custom icon**
   - Right-click on your Desktop
   - Select "New Folder" and name it "Vocab Assistant"
   - Drag your `launch_vocab.sh` file into this folder
   - Right-click the script → "Get Info"
   - Click the icon in the top-left corner
   - Drag `assets/icon.png` onto the icon area
   - Close the info window

3. **Double-click to launch!**

### Windows Setup

1. **Create the launcher script**
   ```batch
   # Navigate to your project directory
   cd C:\path\to\your\word-game
   
   # Create the launcher script
   echo @echo off > launch_vocab.bat
   echo cd /d "%~dp0" >> launch_vocab.bat
   echo call venv\Scripts\activate.bat >> launch_vocab.bat
   echo streamlit run code\app.py >> launch_vocab.bat
   ```2. **Create desktop shortcut with custom icon**
   - Right-click on your Desktop
   - Select "New" → "Shortcut"
   - Browse to your `launch_vocab.bat` file
   - Name it "Vocab Assistant"
   - Right-click the shortcut → "Properties"
   - Click "Change Icon"
   - Browse to `assets\icon.png` and select it
   - Click "OK" to apply

3. **Double-click to launch!**

### Linux Setup

1. **Create the launcher script**
   ```bash
   # Navigate to your project directory
   cd /path/to/your/word-game
   
   # Create the launcher script
   cat > launch_vocab.sh << 'EOF'
   #!/bin/bash
   cd "$(dirname "$0")"
   source venv/bin/activate 2>/dev/null || true
   streamlit run code/app.py
   EOF
   
   # Make it executable
   chmod +x launch_vocab.sh
   ```

2. **Create desktop shortcut with custom icon**
   - Right-click on your Desktop
   - Select "Create Launcher"
   - Set the command to: `/path/to/your/word-game/launch_vocab.sh`
   - Set the name to "Vocab Assistant"
   - Click the icon button and browse to `assets/icon.png`
   - Click "OK" to create the launcher

3. **Double-click to launch!**

### Troubleshooting Desktop Launcher

- **"Command not found"**: Make sure you're in the correct project directory
- **"Permission denied"**: Run `chmod +x launch_vocab.sh` (macOS/Linux)
- **Virtual environment issues**: Ensure your venv is properly activated in the script
- **Port already in use**: The app will automatically use the next available port
- **Icon not showing**: Make sure `assets/icon.png` exists in your project directory

---

**Happy Learning! 🎓**

---


