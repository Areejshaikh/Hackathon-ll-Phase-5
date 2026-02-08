import React, { useState, useEffect } from 'react';
import { useWebSocket } from '@/hooks/useWebSocket';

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

interface TaskManagementProps {
  userId: string; // Add userId prop for WebSocket connection
  onTaskUpdate: (updatedTask: Task) => void;
}

const TaskManagement: React.FC<TaskManagementProps> = ({ userId, onTaskUpdate }) => {
  const [tasks, setTasks] = useState<Task[]>([
    {
      id: '1',
      user_id: userId,
      title: 'Sample Task 1',
      description: 'This is a sample task',
      status: 'to-do',
      priority: 'medium',
      due_date: '2023-12-31T10:00:00',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      tags: ['work', 'important']
    },
    {
      id: '2',
      user_id: userId,
      title: 'Sample Task 2',
      status: 'in-progress',
      priority: 'high',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      tags: ['personal']
    }
  ]);

  const [searchQuery, setSearchQuery] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');
  const [filterPriority, setFilterPriority] = useState('all');
  const [sortBy, setSortBy] = useState('created');
  const [newTag, setNewTag] = useState('');
  const [selectedTask, setSelectedTask] = useState<Task | null>(null);

  // Use WebSocket hook for real-time synchronization
  const { isConnected, messages } = useWebSocket(userId);

  // Filter and sort tasks based on criteria
  const filteredTasks = tasks
    .filter(task => {
      const matchesSearch = task.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                           (task.description && task.description.toLowerCase().includes(searchQuery.toLowerCase())) ||
                           task.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchesStatus = filterStatus === 'all' || task.status === filterStatus;
      const matchesPriority = filterPriority === 'all' || task.priority === filterPriority;

      return matchesSearch && matchesStatus && matchesPriority;
    })
    .sort((a, b) => {
      if (sortBy === 'priority') {
        const priorityOrder: Record<string, number> = { urgent: 4, high: 3, medium: 2, low: 1 };
        return priorityOrder[b.priority] - priorityOrder[a.priority];
      } else if (sortBy === 'due_date') {
        if (!a.due_date) return 1;
        if (!b.due_date) return -1;
        return new Date(a.due_date).getTime() - new Date(b.due_date).getTime();
      } else {
        return new Date(b.due_date || '').getTime() - new Date(a.due_date || '').getTime();
      }
    });

  // Handle WebSocket messages to update tasks in real-time
  useEffect(() => {
    if (messages.length > 0) {
      const latestMessage = messages[messages.length - 1];
      
      switch (latestMessage.type) {
        case 'task_created':
          if (latestMessage.task.user_id === userId) {
            setTasks(prev => [...prev, latestMessage.task]);
          }
          break;
        case 'task_updated':
          if (latestMessage.task.user_id === userId) {
            setTasks(prev => 
              prev.map(task => 
                task.id === latestMessage.task.id ? latestMessage.task : task
              )
            );
          }
          break;
        case 'task_deleted':
          setTasks(prev => 
            prev.filter(task => task.id !== latestMessage.task_id)
          );
          break;
        default:
          // Handle other message types if needed
          break;
      }
    }
  }, [messages, userId]);

  const handleAddTag = (taskId: string) => {
    if (!newTag.trim()) return;

    setTasks(prevTasks =>
      prevTasks.map(task =>
        task.id === taskId
          ? { ...task, tags: [...task.tags, newTag.trim()] }
          : task
      )
    );

    setNewTag('');
  };

  const handleRemoveTag = (taskId: string, tagToRemove: string) => {
    setTasks(prevTasks =>
      prevTasks.map(task =>
        task.id === taskId
          ? { ...task, tags: task.tags.filter(tag => tag !== tagToRemove) }
          : task
      )
    );
  };

  const handlePriorityChange = (taskId: string, newPriority: string) => {
    setTasks(prevTasks =>
      prevTasks.map(task =>
        task.id === taskId
          ? { ...task, priority: newPriority as any }
          : task
      )
    );
  };

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Task Management</h1>
      
      {/* WebSocket connection status */}
      <div className="mb-4 p-2 rounded-md text-sm">
        <span className={`inline-block w-3 h-3 rounded-full mr-2 ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}></span>
        {isConnected ? 'Connected to real-time sync' : 'Connecting to real-time sync...'}
      </div>

      {/* Search and Filter Controls */}
      <div className="bg-white p-4 rounded-lg shadow-md mb-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Search</label>
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search tasks..."
              className="w-full border border-gray-300 rounded-md p-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              className="w-full border border-gray-300 rounded-md p-2"
            >
              <option value="all">All</option>
              <option value="to-do">To Do</option>
              <option value="in-progress">In Progress</option>
              <option value="completed">Completed</option>
              <option value="archived">Archived</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Priority</label>
            <select
              value={filterPriority}
              onChange={(e) => setFilterPriority(e.target.value)}
              className="w-full border border-gray-300 rounded-md p-2"
            >
              <option value="all">All</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="urgent">Urgent</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Sort By</label>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="w-full border border-gray-300 rounded-md p-2"
            >
              <option value="created">Newest First</option>
              <option value="priority">Priority</option>
              <option value="due_date">Due Date</option>
            </select>
          </div>
        </div>
      </div>

      {/* Task List */}
      <div className="space-y-4">
        {filteredTasks.map(task => (
          <div key={task.id} className="bg-white p-4 rounded-lg shadow-md">
            <div className="flex justify-between items-start">
              <div>
                <h3 className="text-lg font-semibold text-gray-800">{task.title}</h3>
                {task.description && (
                  <p className="text-gray-600 mt-1">{task.description}</p>
                )}

                <div className="flex items-center mt-2 space-x-4">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                    task.status === 'completed' ? 'bg-green-100 text-green-800' :
                    task.status === 'in-progress' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-blue-100 text-blue-800'
                  }`}>
                    {task.status.replace('-', ' ')}
                  </span>

                  <select
                    value={task.priority}
                    onChange={(e) => handlePriorityChange(task.id, e.target.value)}
                    className={`px-2 py-1 rounded text-xs font-medium ${
                      task.priority === 'urgent' ? 'bg-red-100 text-red-800' :
                      task.priority === 'high' ? 'bg-orange-100 text-orange-800' :
                      task.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-green-100 text-green-800'
                    }`}
                  >
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                    <option value="urgent">Urgent</option>
                  </select>

                  {task.due_date && (
                    <span className="text-xs text-gray-500">
                      Due: {new Date(task.due_date).toLocaleDateString()}
                    </span>
                  )}
                </div>

                {/* Tags */}
                <div className="mt-3">
                  <div className="flex flex-wrap gap-2">
                    {task.tags.map(tag => (
                      <span
                        key={tag}
                        className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-indigo-100 text-indigo-800"
                      >
                        {tag}
                        <button
                          onClick={() => handleRemoveTag(task.id, tag)}
                          className="ml-1 text-indigo-600 hover:text-indigo-800"
                        >
                          ×
                        </button>
                      </span>
                    ))}

                    <div className="flex">
                      <input
                        type="text"
                        value={newTag}
                        onChange={(e) => setNewTag(e.target.value)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter') {
                            handleAddTag(task.id);
                          }
                        }}
                        placeholder="Add tag..."
                        className="text-xs border border-gray-300 rounded-l px-2 py-1"
                      />
                      <button
                        onClick={() => handleAddTag(task.id)}
                        className="bg-indigo-500 text-white px-2 py-1 rounded-r text-xs"
                      >
                        Add
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <button
                onClick={() => setSelectedTask(task)}
                className="text-indigo-600 hover:text-indigo-900"
              >
                Edit
              </button>
            </div>
          </div>
        ))}
      </div>

      {filteredTasks.length === 0 && (
        <div className="text-center py-8 text-gray-500">
          No tasks found matching your criteria
        </div>
      )}
    </div>
  );
};

export default TaskManagement;