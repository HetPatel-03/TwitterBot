"""
Assignment 2: Twitter - Subscriber
Distributed Pub-Sub Application using MQTT Protocol

This script implements a Twitter-like subscriber that allows users to:
- Subscribe to hashtags (MQTT topics)
- Receive real-time tweets from subscribed topics
- Unsubscribe from topics
- Display tweets in a scrollable feed
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import paho.mqtt.client as mqtt
from datetime import datetime
import json


class TwitterSubscriber:
    """Subscriber GUI for receiving tweets via MQTT"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Twitter Subscriber - MQTT")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        # MQTT Configuration
        self.broker = "test.mosquitto.org"
        self.port = 1883
        self.client = None
        self.connected = False
        self.subscribed_topics = set()  # Track subscribed topics
        
        # Setup GUI
        self.setup_gui()
        
        # Connect to MQTT broker
        self.connect_to_broker()
    
    def setup_gui(self):
        """Create and configure the GUI components"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Configure root grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="📱 Twitter Subscriber", 
            font=("Arial", 18, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Hashtag input section
        hashtag_frame = ttk.Frame(main_frame)
        hashtag_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        hashtag_frame.columnconfigure(1, weight=1)
        
        hashtag_label = ttk.Label(hashtag_frame, text="Hashtag (#topic):", font=("Arial", 10))
        hashtag_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.hashtag_entry = ttk.Entry(hashtag_frame, width=30, font=("Arial", 10))
        self.hashtag_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        self.hashtag_entry.insert(0, "#python")  # Default hashtag
        self.hashtag_entry.bind('<Return>', lambda e: self.subscribe_to_hashtag())
        
        # Subscribe button
        self.subscribe_button = ttk.Button(
            hashtag_frame,
            text="➕ Subscribe",
            command=self.subscribe_to_hashtag,
            state=tk.DISABLED
        )
        self.subscribe_button.grid(row=0, column=2, padx=5)
        
        # Unsubscribe button
        self.unsubscribe_button = ttk.Button(
            hashtag_frame,
            text="➖ Unsubscribe",
            command=self.unsubscribe_from_hashtag,
            state=tk.DISABLED
        )
        self.unsubscribe_button.grid(row=0, column=3, padx=5)
        
        # Connection status
        self.status_label = ttk.Label(
            main_frame, 
            text="Status: Connecting...", 
            font=("Arial", 9),
            foreground="orange"
        )
        self.status_label.grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        
        # Subscribed topics display
        topics_label = ttk.Label(
            main_frame,
            text="Subscribed Topics:",
            font=("Arial", 9, "bold")
        )
        topics_label.grid(row=3, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        
        self.topics_display = ttk.Label(
            main_frame,
            text="None",
            font=("Arial", 9),
            foreground="gray"
        )
        self.topics_display.grid(row=4, column=0, columnspan=3, sticky=tk.W, pady=(0, 10))
        
        # Tweets display area
        tweets_label = ttk.Label(
            main_frame,
            text="📥 Tweet Feed:",
            font=("Arial", 10, "bold")
        )
        tweets_label.grid(row=5, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        
        # Scrolled text area for tweets
        self.tweets_display = scrolledtext.ScrolledText(
            main_frame,
            width=70,
            height=20,
            font=("Arial", 10),
            wrap=tk.WORD,
            state=tk.DISABLED,
            bg="#f5f5f5"
        )
        self.tweets_display.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Configure text tags for styling
        self.tweets_display.tag_config("timestamp", foreground="gray", font=("Arial", 8))
        self.tweets_display.tag_config("topic", foreground="blue", font=("Arial", 9, "bold"))
        self.tweets_display.tag_config("username", foreground="green", font=("Arial", 10, "bold"))
        self.tweets_display.tag_config("message", foreground="black", font=("Arial", 10))
        self.tweets_display.tag_config("separator", foreground="lightgray")
        
        # Clear button
        clear_button = ttk.Button(
            main_frame,
            text="🗑️ Clear Feed",
            command=self.clear_feed
        )
        clear_button.grid(row=7, column=0, columnspan=3, pady=10)
        
        # Info label
        info_label = ttk.Label(
            main_frame,
            text=f"Broker: {self.broker}:{self.port}",
            font=("Arial", 8),
            foreground="gray"
        )
        info_label.grid(row=8, column=0, columnspan=3, pady=5)
    
    def connect_to_broker(self):
        """Connect to MQTT broker"""
        try:
            self.client = mqtt.Client()
            self.client.on_connect = self.on_connect
            self.client.on_disconnect = self.on_disconnect
            self.client.on_message = self.on_message
            
            # Connect to broker
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect to broker:\n{str(e)}")
            self.status_label.config(text="Status: Connection Failed", foreground="red")
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback when connected to broker"""
        if rc == 0:
            self.connected = True
            self.status_label.config(text="Status: Connected ✓", foreground="green")
            self.subscribe_button.config(state=tk.NORMAL)
            self.unsubscribe_button.config(state=tk.NORMAL)
            self.add_system_message("Connected to MQTT broker successfully!")
        else:
            self.connected = False
            self.status_label.config(text=f"Status: Connection Failed (Code: {rc})", foreground="red")
            self.subscribe_button.config(state=tk.DISABLED)
            self.unsubscribe_button.config(state=tk.DISABLED)
    
    def on_disconnect(self, client, userdata, rc):
        """Callback when disconnected from broker"""
        self.connected = False
        self.status_label.config(text="Status: Disconnected", foreground="red")
        self.subscribe_button.config(state=tk.DISABLED)
        self.unsubscribe_button.config(state=tk.DISABLED)
        self.add_system_message("Disconnected from MQTT broker.")
    
    def on_message(self, client, userdata, msg):
        """Callback when a message is received"""
        try:
            topic = msg.topic
            message = msg.payload.decode('utf-8')
            
            # Display the tweet in real-time
            self.display_tweet(topic, message)
        except Exception as e:
            self.add_system_message(f"Error processing message: {str(e)}")
    
    def subscribe_to_hashtag(self):
        """Subscribe to a hashtag (MQTT topic)"""
        if not self.connected:
            messagebox.showwarning("Not Connected", "Please wait for connection to broker.")
            return
        
        hashtag = self.hashtag_entry.get().strip()
        
        if not hashtag:
            messagebox.showwarning("Invalid Input", "Please enter a hashtag (topic).")
            return
        
        # Ensure hashtag starts with #
        if not hashtag.startswith("#"):
            hashtag = "#" + hashtag
        
        # Topic is the hashtag (without # for MQTT topic)
        topic = hashtag[1:] if hashtag.startswith("#") else hashtag
        
        try:
            # Subscribe to topic
            result, mid = self.client.subscribe(topic, qos=1)
            
            if result == mqtt.MQTT_ERR_SUCCESS:
                self.subscribed_topics.add(hashtag)
                self.update_topics_display()
                self.add_system_message(f"Subscribed to {hashtag}")
                messagebox.showinfo("Success", f"Subscribed to {hashtag}!")
            else:
                messagebox.showerror("Subscribe Error", "Failed to subscribe to topic.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
    
    def unsubscribe_from_hashtag(self):
        """Unsubscribe from a hashtag (MQTT topic)"""
        if not self.connected:
            messagebox.showwarning("Not Connected", "Please wait for connection to broker.")
            return
        
        hashtag = self.hashtag_entry.get().strip()
        
        if not hashtag:
            messagebox.showwarning("Invalid Input", "Please enter a hashtag (topic).")
            return
        
        # Ensure hashtag starts with #
        if not hashtag.startswith("#"):
            hashtag = "#" + hashtag
        
        # Topic is the hashtag (without # for MQTT topic)
        topic = hashtag[1:] if hashtag.startswith("#") else hashtag
        
        if hashtag not in self.subscribed_topics:
            messagebox.showwarning("Not Subscribed", f"You are not subscribed to {hashtag}.")
            return
        
        try:
            # Unsubscribe from topic
            result, mid = self.client.unsubscribe(topic)
            
            if result == mqtt.MQTT_ERR_SUCCESS:
                self.subscribed_topics.discard(hashtag)
                self.update_topics_display()
                self.add_system_message(f"Unsubscribed from {hashtag}")
                messagebox.showinfo("Success", f"Unsubscribed from {hashtag}!")
            else:
                messagebox.showerror("Unsubscribe Error", "Failed to unsubscribe from topic.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
    
    def update_topics_display(self):
        """Update the display of subscribed topics"""
        if self.subscribed_topics:
            topics_text = ", ".join(sorted(self.subscribed_topics))
            self.topics_display.config(text=topics_text, foreground="blue")
        else:
            self.topics_display.config(text="None", foreground="gray")
    
    def display_tweet(self, topic, message):
        """Display a received tweet in the feed"""
        self.tweets_display.config(state=tk.NORMAL)
        
        # Get current timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Format: <username>: <tweet_message>
        if ":" in message:
            username, tweet_msg = message.split(":", 1)
            username = username.strip()
            tweet_msg = tweet_msg.strip()
        else:
            username = "Unknown"
            tweet_msg = message
        
        # Insert tweet with formatting
        self.tweets_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.tweets_display.insert(tk.END, f"#{topic} ", "topic")
        self.tweets_display.insert(tk.END, f"@{username}: ", "username")
        self.tweets_display.insert(tk.END, f"{tweet_msg}\n", "message")
        self.tweets_display.insert(tk.END, "-" * 70 + "\n", "separator")
        
        # Auto-scroll to bottom
        self.tweets_display.see(tk.END)
        
        self.tweets_display.config(state=tk.DISABLED)
    
    def add_system_message(self, message):
        """Add a system message to the feed"""
        self.tweets_display.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.tweets_display.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.tweets_display.insert(tk.END, f"SYSTEM: {message}\n", "message")
        self.tweets_display.insert(tk.END, "-" * 70 + "\n", "separator")
        
        # Auto-scroll to bottom
        self.tweets_display.see(tk.END)
        
        self.tweets_display.config(state=tk.DISABLED)
    
    def clear_feed(self):
        """Clear the tweet feed"""
        self.tweets_display.config(state=tk.NORMAL)
        self.tweets_display.delete("1.0", tk.END)
        self.tweets_display.config(state=tk.DISABLED)
        self.add_system_message("Feed cleared.")
    
    def on_closing(self):
        """Handle window closing"""
        if self.client:
            # Unsubscribe from all topics
            for hashtag in list(self.subscribed_topics):
                topic = hashtag[1:] if hashtag.startswith("#") else hashtag
                try:
                    self.client.unsubscribe(topic)
                except:
                    pass
            
            self.client.loop_stop()
            self.client.disconnect()
        self.root.destroy()


def main():
    """Main function to run the subscriber application"""
    root = tk.Tk()
    app = TwitterSubscriber(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()

