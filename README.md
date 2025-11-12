# Twitter-like Distributed Pub-Sub Application

A Twitter-like distributed messaging application built using the MQTT (Message Queuing Telemetry Transport) protocol. This project implements a publish-subscribe pattern where users can publish tweets to hashtag topics and subscribe to receive real-time updates from those topics.

## 🎯 Features

### Publisher Application
- **User-friendly GUI** for composing and publishing tweets
- **Username input** to identify tweet authors
- **Hashtag-based topics** for organizing tweets
- **Real-time publishing** to MQTT broker
- **Connection status indicators**
- **Character count** for tweet messages

### Subscriber Application
- **Subscribe/Unsubscribe** to hashtag topics dynamically
- **Real-time tweet feed** with automatic updates
- **Formatted display** showing timestamps, topics, usernames, and messages
- **Scrollable feed** for viewing multiple tweets
- **Multiple topic subscriptions** support
- **Connection status monitoring**
- **Feed clearing** functionality

## 🛠️ Technologies Used

- **Python 3** - Programming language
- **Tkinter** - GUI framework
- **Paho MQTT Client** - MQTT protocol implementation
- **MQTT Protocol** - Message queuing and telemetry transport

## 📋 Prerequisites

- Python 3.x installed
- Internet connection (for public broker) or local MQTT broker (Mosquitto)

## 🔧 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd <repository-directory>
```

2. Install required dependencies:
```bash
pip install paho-mqtt
```

Note: Tkinter is typically included with Python installations. If not available, install it using your system's package manager.

## 🚀 Usage

### Running the Publisher

```bash
python publisher.py
```

1. Enter your username
2. Enter a hashtag (e.g., `#python`, `#tech`)
3. Compose your tweet message
4. Click "Publish Tweet" to send it to the MQTT broker

### Running the Subscriber

```bash
python subscriber.py
```

1. Wait for connection to the MQTT broker
2. Enter a hashtag in the input field
3. Click "Subscribe" to start receiving tweets for that topic
4. View incoming tweets in the feed
5. Use "Unsubscribe" to stop receiving updates for a topic

## ⚙️ Configuration

The applications are configured to use a **public MQTT broker** (`test.mosquitto.org` on port 1883) by default. To use a **local broker**:

1. Install and run Mosquitto broker locally
2. Edit `publisher.py` and `subscriber.py`
3. Change the `broker` variable to `"localhost"` (or your broker IP)
4. Optionally change the `port` if using a non-standard port

```python
# In both publisher.py and subscriber.py
self.broker = "localhost"  # Change from "test.mosquitto.org"
self.port = 1883  # Default MQTT port
```

## 🔄 How It Works

### Architecture

The system follows a **publish-subscribe pattern**:

1. **Publisher** publishes messages to MQTT topics (hashtags)
2. **MQTT Broker** receives and routes messages to subscribers
3. **Subscribers** receive messages for topics they've subscribed to

### Message Format

Messages are formatted as: `username: tweet_message`

Topics correspond to hashtags without the '#' symbol (e.g., `#python` → topic `python`)

### Key Features

- **Decoupled Communication**: Publishers and subscribers don't need to know about each other
- **Real-time Updates**: Messages are delivered instantly to all subscribers
- **Scalable**: Supports multiple publishers and subscribers
- **Topic-based Routing**: Messages are filtered by hashtag topics
- **QoS Level 1**: Ensures message delivery at least once

## 📝 Example Workflow

1. **Start multiple subscribers** subscribing to `#python`
2. **Start a publisher** and publish a tweet to `#python`
3. **All subscribers** receive the tweet in real-time
4. **Subscribers can subscribe/unsubscribe** dynamically
5. **Multiple publishers** can publish to the same topic

## 🎨 GUI Features

- Clean and intuitive user interface
- Real-time connection status indicators
- Formatted tweet display with color coding
- System messages for connection events
- Responsive layout with scrollable feeds

## 📚 Project Structure

```
.
├── publisher.py      # Publisher application
├── subscriber.py     # Subscriber application
└── README.md        # Project documentation
```

## 🔒 Notes

- This application uses a public MQTT broker for demonstration purposes
- For production use, consider using a private broker with authentication
- Messages are sent in plain text (no encryption)
- The public broker may have rate limiting or connection restrictions

## 📄 License

This project is part of an academic assignment for COSC4437 - Distributed Systems.

## 👨‍💻 Author

Developed as Assignment 2 for COSC4437 course.
