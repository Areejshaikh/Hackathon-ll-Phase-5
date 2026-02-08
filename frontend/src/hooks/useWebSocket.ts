import { useEffect, useRef, useState } from 'react';
import { BACKEND_URL } from '@/config';

// Define types for WebSocket messages
interface WebSocketMessage {
  type: string;
  task?: any;
  reminder?: any;
  timestamp: string;
}

// Define types for tasks and reminders
interface Task {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  status: string;
  priority: string;
  due_date?: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
  tags: string[];
  recurrence_pattern?: any;
}

interface Reminder {
  id: string;
  task_id: string;
  user_id: string;
  scheduled_time: string;
  sent_time?: string;
  method: string;
  status: string;
  created_at: string;
  updated_at: string;
}

// WebSocket hook for real-time synchronization
export const useWebSocket = (userId: string) => {
  const wsRef = useRef<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [messages, setMessages] = useState<WebSocketMessage[]>([]);
  
  // Function to initialize WebSocket connection
  const connect = () => {
    if (typeof window === 'undefined') return; // Only run in browser
    
    const wsUrl = `${BACKEND_URL.replace('http', 'ws')}/ws/${userId}`;
    
    try {
      const ws = new WebSocket(wsUrl);
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
      };
      
      ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          setMessages(prev => [...prev, message]);
          
          // Handle different message types
          switch (message.type) {
            case 'task_created':
              handleTaskCreated(message.task);
              break;
            case 'task_updated':
              handleTaskUpdated(message.task);
              break;
            case 'task_deleted':
              handleTaskDeleted(message.task_id);
              break;
            case 'reminder_created':
              handleReminderCreated(message.reminder);
              break;
            case 'reminder_sent':
              handleReminderSent(message.reminder);
              break;
            default:
              console.log('Received unknown message type:', message.type);
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };
      
      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setIsConnected(false);
      };
      
      wsRef.current = ws;
    } catch (error) {
      console.error('Error creating WebSocket connection:', error);
    }
  };
  
  // Function to disconnect WebSocket
  const disconnect = () => {
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
      setIsConnected(false);
    }
  };
  
  // Handler functions for different message types
  const handleTaskCreated = (task: Task) => {
    console.log('Task created:', task);
    // In a real implementation, this would update the task list in the UI
    // For example, by calling a callback function passed from the parent component
  };
  
  const handleTaskUpdated = (task: Task) => {
    console.log('Task updated:', task);
    // In a real implementation, this would update the specific task in the UI
  };
  
  const handleTaskDeleted = (taskId: string) => {
    console.log('Task deleted:', taskId);
    // In a real implementation, this would remove the task from the UI
  };
  
  const handleReminderCreated = (reminder: Reminder) => {
    console.log('Reminder created:', reminder);
    // In a real implementation, this would update the reminder list in the UI
  };
  
  const handleReminderSent = (reminder: Reminder) => {
    console.log('Reminder sent:', reminder);
    // In a real implementation, this would update the reminder status in the UI
  };
  
  // Effect to manage WebSocket lifecycle
  useEffect(() => {
    connect();
    
    return () => {
      disconnect();
    };
  }, [userId]); // Reconnect when userId changes
  
  return {
    isConnected,
    messages,
    sendMessage: (message: any) => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify(message));
      } else {
        console.warn('WebSocket not connected, could not send message');
      }
    },
    reconnect: connect
  };
};