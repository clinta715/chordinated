"""
Plugin Communication System

Handles inter-plugin communication and messaging.
"""

import asyncio
import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
import threading
import queue
import time


class MessageType(Enum):
    """Types of plugin messages."""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    BROADCAST = "broadcast"
    ERROR = "error"
    STATUS = "status"
    COMMAND = "command"
    DATA = "data"


class MessagePriority(Enum):
    """Message priority levels."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


@dataclass
class PluginMessage:
    """Represents a message between plugins."""
    message_id: str
    sender: str
    recipient: str
    message_type: MessageType
    priority: MessagePriority = MessagePriority.NORMAL
    subject: str = ""
    data: Any = None
    timestamp: float = field(default_factory=time.time)
    correlation_id: Optional[str] = None
    headers: Dict[str, str] = field(default_factory=dict)
    requires_response: bool = False
    timeout: float = 30.0  # seconds

    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary."""
        return {
            'message_id': self.message_id,
            'sender': self.sender,
            'recipient': self.recipient,
            'message_type': self.message_type.value,
            'priority': self.priority.value,
            'subject': self.subject,
            'data': self.data,
            'timestamp': self.timestamp,
            'correlation_id': self.correlation_id,
            'headers': self.headers,
            'requires_response': self.requires_response,
            'timeout': self.timeout
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PluginMessage':
        """Create message from dictionary."""
        return cls(
            message_id=data['message_id'],
            sender=data['sender'],
            recipient=data['recipient'],
            message_type=MessageType(data['message_type']),
            priority=MessagePriority(data.get('priority', MessagePriority.NORMAL.value)),
            subject=data.get('subject', ''),
            data=data.get('data'),
            timestamp=data.get('timestamp', time.time()),
            correlation_id=data.get('correlation_id'),
            headers=data.get('headers', {}),
            requires_response=data.get('requires_response', False),
            timeout=data.get('timeout', 30.0)
        )

    def to_json(self) -> str:
        """Convert message to JSON string."""
        return json.dumps(self.to_dict(), default=str)

    @classmethod
    def from_json(cls, json_str: str) -> 'PluginMessage':
        """Create message from JSON string."""
        return cls.from_dict(json.loads(json_str))


class MessageHandler(ABC):
    """Abstract base class for message handlers."""

    @abstractmethod
    async def handle_message(self, message: PluginMessage) -> Optional[Any]:
        """Handle an incoming message.

        Args:
            message: The message to handle

        Returns:
            Response data if the message requires a response, None otherwise
        """
        pass

    def can_handle(self, message: PluginMessage) -> bool:
        """Check if this handler can handle the given message.

        Args:
            message: The message to check

        Returns:
            True if this handler can handle the message
        """
        return True  # Default implementation accepts all messages


class PluginCommunicationManager:
    """Manages communication between plugins."""

    def __init__(self, plugin_name: str):
        self.plugin_name = plugin_name
        self.logger = logging.getLogger(f'chordmaster.plugin.comm.{plugin_name}')
        self._message_queue: queue.Queue[PluginMessage] = queue.Queue()
        self._response_queue: Dict[str, queue.Queue] = {}
        self._handlers: Dict[str, MessageHandler] = {}
        self._lock = threading.RLock()
        self._running = False
        self._worker_thread: Optional[threading.Thread] = None

    def start(self) -> None:
        """Start the communication manager."""
        if self._running:
            self.logger.warning("Communication manager is already running")
            return

        self._running = True
        self._worker_thread = threading.Thread(target=self._message_worker, daemon=True)
        self._worker_thread.start()
        self.logger.info("Communication manager started")

    def stop(self) -> None:
        """Stop the communication manager."""
        if not self._running:
            return

        self._running = False
        if self._worker_thread:
            self._worker_thread.join(timeout=5.0)

        self.logger.info("Communication manager stopped")

    def send_message(self, sender: str, recipient: str, message_type: str,
                    data: Any, **kwargs) -> PluginMessage:
        """Send a message to another plugin.

        Args:
            sender: Name of the sending plugin
            recipient: Name of the recipient plugin
            message_type: Type of message
            data: Message data
            **kwargs: Additional message parameters

        Returns:
            The created message object
        """
        message = PluginMessage(
            message_id=self._generate_message_id(),
            sender=sender,
            recipient=recipient,
            message_type=MessageType(message_type),
            data=data,
            **kwargs
        )

        self._message_queue.put(message)
        self.logger.debug(f"Sent message: {message.message_id} -> {recipient}")
        return message

    def send_request(self, recipient: str, request_type: str, data: Any,
                    timeout: float = 30.0) -> Optional[Any]:
        """Send a request and wait for response.

        Args:
            recipient: Name of the recipient plugin
            request_type: Type of request
            data: Request data
            timeout: Timeout in seconds

        Returns:
            Response data if received, None if timeout or error
        """
        message = self.send_message(
            sender=self.plugin_name,
            recipient=recipient,
            message_type='request',
            data=data,
            subject=request_type,
            requires_response=True,
            timeout=timeout
        )

        # Wait for response
        response_queue = queue.Queue()
        with self._lock:
            self._response_queue[message.message_id] = response_queue

        try:
            response = response_queue.get(timeout=timeout)
            if isinstance(response, Exception):
                raise response
            return response
        except queue.Empty:
            self.logger.warning(f"Timeout waiting for response to {message.message_id}")
            return None
        except Exception as e:
            self.logger.error(f"Error waiting for response: {e}")
            return None
        finally:
            with self._lock:
                self._response_queue.pop(message.message_id, None)

    def broadcast_message(self, message_type: str, data: Any, **kwargs) -> List[PluginMessage]:
        """Broadcast a message to all plugins.

        Args:
            message_type: Type of message
            data: Message data
            **kwargs: Additional message parameters

        Returns:
            List of sent messages
        """
        # This would typically send to a central message broker
        # For now, we'll return an empty list
        self.logger.debug(f"Broadcasting message type: {message_type}")
        return []

    def register_handler(self, message_type: str, handler: MessageHandler) -> None:
        """Register a message handler.

        Args:
            message_type: Type of message to handle
            handler: Message handler instance
        """
        self._handlers[message_type] = handler
        self.logger.debug(f"Registered handler for message type: {message_type}")

    def unregister_handler(self, message_type: str) -> None:
        """Unregister a message handler.

        Args:
            message_type: Type of message to unregister
        """
        if message_type in self._handlers:
            del self._handlers[message_type]
            self.logger.debug(f"Unregistered handler for message type: {message_type}")

    def _message_worker(self) -> None:
        """Worker thread to process outgoing messages."""
        while self._running:
            try:
                # Process outgoing messages
                if not self._message_queue.empty():
                    message = self._message_queue.get(timeout=1.0)
                    self._process_message(message)

            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Error in message worker: {e}")

    def _process_message(self, message: PluginMessage) -> None:
        """Process a message for delivery."""
        try:
            if message.message_type == MessageType.RESPONSE:
                self._handle_response(message)
            else:
                # For other message types, we'd typically send to a message broker
                # For now, we'll just log
                self.logger.debug(f"Would send message: {message.message_id} -> {message.recipient}")

        except Exception as e:
            self.logger.error(f"Error processing message {message.message_id}: {e}")

    def _handle_response(self, message: PluginMessage) -> None:
        """Handle a response message."""
        if message.correlation_id and message.correlation_id in self._response_queue:
            response_queue = self._response_queue[message.correlation_id]
            response_queue.put(message.data)

    def _generate_message_id(self) -> str:
        """Generate a unique message ID."""
        return f"{self.plugin_name}_{int(time.time() * 1000000)}_{id(self) % 1000}"


class MessageRouter:
    """Routes messages between plugins."""

    def __init__(self):
        self._plugin_managers: Dict[str, PluginCommunicationManager] = {}
        self._lock = threading.RLock()

    def register_plugin_manager(self, plugin_name: str, manager: PluginCommunicationManager) -> None:
        """Register a plugin's communication manager.

        Args:
            plugin_name: Name of the plugin
            manager: Plugin's communication manager
        """
        with self._lock:
            self._plugin_managers[plugin_name] = manager

    def unregister_plugin_manager(self, plugin_name: str) -> None:
        """Unregister a plugin's communication manager.

        Args:
            plugin_name: Name of the plugin
        """
        with self._lock:
            self._plugin_managers.pop(plugin_name, None)

    def route_message(self, message: PluginMessage) -> bool:
        """Route a message to its recipient.

        Args:
            message: Message to route

        Returns:
            True if message was delivered, False otherwise
        """
        with self._lock:
            if message.recipient not in self._plugin_managers:
                return False

            recipient_manager = self._plugin_managers[message.recipient]

            # In a real implementation, this would send the message
            # For now, we'll just queue it
            recipient_manager._message_queue.put(message)
            return True

    def broadcast_message(self, message: PluginMessage, exclude: List[str] = None) -> int:
        """Broadcast a message to all registered plugins.

        Args:
            message: Message to broadcast
            exclude: List of plugin names to exclude

        Returns:
            Number of plugins the message was sent to
        """
        if exclude is None:
            exclude = [message.sender]

        delivered_count = 0
        with self._lock:
            for plugin_name, manager in self._plugin_managers.items():
                if plugin_name not in exclude:
                    try:
                        manager._message_queue.put(message)
                        delivered_count += 1
                    except Exception:
                        continue

        return delivered_count


class RequestResponseHandler:
    """Handles request-response message patterns."""

    def __init__(self, communication_manager: PluginCommunicationManager):
        self.comm_manager = communication_manager
        self._pending_requests: Dict[str, asyncio.Future] = {}

    async def send_request(self, recipient: str, request_type: str, data: Any,
                          timeout: float = 30.0) -> Any:
        """Send a request and wait for response asynchronously.

        Args:
            recipient: Name of the recipient plugin
            request_type: Type of request
            data: Request data
            timeout: Timeout in seconds

        Returns:
            Response data

        Raises:
            TimeoutError: If the request times out
            Exception: If there's an error in the request
        """
        message = self.comm_manager.send_message(
            sender=self.comm_manager.plugin_name,
            recipient=recipient,
            message_type='request',
            data=data,
            subject=request_type,
            requires_response=True,
            timeout=timeout
        )

        # Create future for response
        future = asyncio.Future()
        self._pending_requests[message.message_id] = future

        try:
            response = await asyncio.wait_for(future, timeout=timeout)
            return response
        except asyncio.TimeoutError:
            raise TimeoutError(f"Request {message.message_id} timed out")
        finally:
            self._pending_requests.pop(message.message_id, None)

    def handle_response(self, message: PluginMessage) -> None:
        """Handle a response message.

        Args:
            message: Response message
        """
        if (message.correlation_id and
            message.correlation_id in self._pending_requests):
            future = self._pending_requests[message.correlation_id]
            if not future.done():
                future.set_result(message.data)


class EventDrivenHandler(MessageHandler):
    """Message handler that emits events for messages."""

    def __init__(self, event_emitter: Callable[[str, Any], None]):
        self.event_emitter = event_emitter

    async def handle_message(self, message: PluginMessage) -> Optional[Any]:
        """Handle message by emitting an event."""
        self.event_emitter(f"message_{message.message_type.value}", message)
        return None


class SynchronousMessageBridge:
    """Bridge for synchronous message handling in async environments."""

    def __init__(self, communication_manager: PluginCommunicationManager):
        self.comm_manager = communication_manager
        self._loop = None

    def set_event_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        """Set the event loop for async operations."""
        self._loop = loop

    def send_message_sync(self, recipient: str, message_type: str, data: Any, **kwargs) -> PluginMessage:
        """Send a message synchronously."""
        return self.comm_manager.send_message(
            self.comm_manager.plugin_name,
            recipient,
            message_type,
            data,
            **kwargs
        )

    def send_request_sync(self, recipient: str, request_type: str, data: Any, timeout: float = 30.0) -> Any:
        """Send a request synchronously."""
        if self._loop:
            # Run in event loop
            future = asyncio.run_coroutine_threadsafe(
                self._send_request_async(recipient, request_type, data, timeout),
                self._loop
            )
            return future.result(timeout=timeout + 1.0)
        else:
            # Direct call
            return self.comm_manager.send_request(recipient, request_type, data, timeout)

    async def _send_request_async(self, recipient: str, request_type: str, data: Any, timeout: float) -> Any:
        """Send request asynchronously."""
        # This would need to be implemented with proper async support
        # For now, return None
        return None