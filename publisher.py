"""
Assignment 2: Twitter - Publisher
Distributed Pub-Sub Application using MQTT Protocol

This script implements a Twitter-like publisher that allows users to:
- Enter their username
- Compose tweets
- Specify hashtags (MQTT topics)
- Publish tweets to an MQTT broker
"""

import tkinter as tk
from tkinter import ttk, messagebox
import paho.mqtt.client as mqtt
import json
from datetime import datetime


class TwitterPublisher:
    """Publisher GUI for posting tweets via MQTT"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Twitter Publisher - MQTT")
        self.root.geometry("500x400")
        self.root.resizable(False, False)
        
        # MQTT Configuration
        self.broker = "test.mosquitto.org"
        self.port = 1883
        self.client = None
        self.connected = False
        
        # Setup GUI
        self.setup_gui()
        
        # Connect to MQTT broker
        self.connect_to_broker()
    
    def setup_gui(self):
        """Create and configure the GUI components"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text="🐦 Twitter Publisher", 
            font=("Arial", 18, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Username field
        username_label = ttk.Label(main_frame, text="Username:", font=("Arial", 10))
        username_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.username_entry = ttk.Entry(main_frame, width=40, font=("Arial", 10))
        self.username_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        self.username_entry.insert(0, "user1")  # Default username
        
        # Hashtag field
        hashtag_label = ttk.Label(main_frame, text="Hashtag (#topic):", font=("Arial", 10))
        hashtag_label.grid(row=2, column=0, sticky=tk.W, pady=5)
        
        self.hashtag_entry = ttk.Entry(main_frame, width=40, font=("Arial", 10))
        self.hashtag_entry.grid(row=2, column=1, pady=5, padx=(10, 0))
        self.hashtag_entry.insert(0, "#python")  # Default hashtag
        
        # Tweet message field
        tweet_label = ttk.Label(main_frame, text="Tweet Message:", font=("Arial", 10))
        tweet_label.grid(row=3, column=0, sticky=tk.W, pady=5)
        
        self.tweet_text = tk.Text(main_frame, width=40, height=8, font=("Arial", 10), wrap=tk.WORD)
        self.tweet_text.grid(row=3, column=1, pady=5, padx=(10, 0))
        
        # Character count label
        self.char_count_label = ttk.Label(
            main_frame, 
            text="0 characters", 
            font=("Arial", 8),
            foreground="gray"
        )
        self.char_count_label.grid(row=4, column=1, sticky=tk.E, padx=(10, 0))
        
        # Bind text change event for character count
        self.tweet_text.bind('<KeyRelease>', self.update_char_count)
        
        # Connection status
        self.status_label = ttk.Label(
            main_frame, 
            text="Status: Connecting...", 
            font=("Arial", 9),
            foreground="orange"
        )
        self.status_label.grid(row=5, column=0, columnspan=2, pady=10)
        
        # Publish button
        self.publish_button = ttk.Button(
            main_frame,
            text="📤 Publish Tweet",
            command=self.publish_tweet,
            state=tk.DISABLED
        )
        self.publish_button.grid(row=6, column=0, columnspan=2, pady=10, ipadx=20, ipady=5)
        
        # Info label
        info_label = ttk.Label(
            main_frame,
            text=f"Broker: {self.broker}:{self.port}",
            font=("Arial", 8),
            foreground="gray"
        )
        info_label.grid(row=7, column=0, columnspan=2, pady=5)
    
    def update_char_count(self, event=None):
        """Update character count label"""
        count = len(self.tweet_text.get("1.0", tk.END)) - 1  # -1 for newline
        self.char_count_label.config(text=f"{count} characters")
    
    def connect_to_broker(self):
        """Connect to MQTT broker"""
        try:
            self.client = mqtt.Client()
            self.client.on_connect = self.on_connect
            self.client.on_disconnect = self.on_disconnect
            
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
            self.publish_button.config(state=tk.NORMAL)
        else:
            self.connected = False
            self.status_label.config(text=f"Status: Connection Failed (Code: {rc})", foreground="red")
            self.publish_button.config(state=tk.DISABLED)
    
    def on_disconnect(self, client, userdata, rc):
        """Callback when disconnected from broker"""
        self.connected = False
        self.status_label.config(text="Status: Disconnected", foreground="red")
        self.publish_button.config(state=tk.DISABLED)
    
    def publish_tweet(self):
        """Publish tweet to MQTT broker"""
        if not self.connected:
            messagebox.showwarning("Not Connected", "Please wait for connection to broker.")
            return
        
        # Get input values
        username = self.username_entry.get().strip()
        hashtag = self.hashtag_entry.get().strip()
        tweet_message = self.tweet_text.get("1.0", tk.END).strip()
        
        # Validation
        if not username:
            messagebox.showwarning("Invalid Input", "Please enter a username.")
            return
        
        if not hashtag:
            messagebox.showwarning("Invalid Input", "Please enter a hashtag (topic).")
            return
        
        if not tweet_message:
            messagebox.showwarning("Invalid Input", "Please enter a tweet message.")
            return
        
        # Format: <username>: <tweet_message>
        formatted_message = f"{username}: {tweet_message}"
        
        # Ensure hashtag starts with #
        if not hashtag.startswith("#"):
            hashtag = "#" + hashtag
        
        # Topic is the hashtag (without # for MQTT topic)
        topic = hashtag[1:] if hashtag.startswith("#") else hashtag
        
        try:
            # Publish to MQTT broker
            result = self.client.publish(topic, formatted_message, qos=1)
            
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                # Show success message
                messagebox.showinfo("Success", f"Tweet published to {hashtag}!")
                
                # Clear tweet message (optional - comment out if you want to keep it)
                # self.tweet_text.delete("1.0", tk.END)
                
                # Update character count
                self.update_char_count()
            else:
                messagebox.showerror("Publish Error", "Failed to publish tweet.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
    
    def on_closing(self):
        """Handle window closing"""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
        self.root.destroy()


def main():
    """Main function to run the publisher application"""
    root = tk.Tk()
    app = TwitterPublisher(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()

