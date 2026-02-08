import React, { useState } from 'react';

interface TaskDetailProps {
  task: {
    id: string;
    title: string;
    description?: string;
    status: string;
    priority: string;
    dueDate?: string;
  };
  onUpdate: (updatedTask: any) => void;
}

const TaskDetail: React.FC<TaskDetailProps> = ({ task, onUpdate }) => {
  const [isEditing, setIsEditing] = useState(false);
  const [title, setTitle] = useState(task.title);
  const [description, setDescription] = useState(task.description || '');
  const [status, setStatus] = useState(task.status);
  const [priority, setPriority] = useState(task.priority);
  const [dueDate, setDueDate] = useState(task.dueDate || '');

  const [reminderTime, setReminderTime] = useState('');
  const [reminderMethod, setReminderMethod] = useState('email');

  const handleSave = () => {
    const updatedTask = {
      ...task,
      title,
      description,
      status,
      priority,
      dueDate: dueDate || undefined
    };

    onUpdate(updatedTask);
    setIsEditing(false);
  };

  const handleSetReminder = () => {
    if (!reminderTime) {
      alert('Please select a reminder time');
      return;
    }

    // In a real app, this would call an API to create a reminder
    console.log(`Setting reminder for task ${task.id} at ${reminderTime} via ${reminderMethod}`);
    
    // Reset form
    setReminderTime('');
    setReminderMethod('email');
    
    alert('Reminder set successfully!');
  };

  return (
    <div className="max-w-2xl mx-auto bg-white p-6 rounded-lg shadow-md">
      <div className="flex justify-between items-start mb-4">
        <h2 className="text-2xl font-bold text-gray-800">{task.title}</h2>
        <button
          onClick={() => setIsEditing(!isEditing)}
          className="bg-blue-500 hover:bg-blue-700 text-white py-1 px-3 rounded text-sm"
        >
          {isEditing ? 'Cancel' : 'Edit'}
        </button>
      </div>

      {isEditing ? (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Title</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="mt-1 block w-full border border-gray-300 rounded-md p-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Description</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="mt-1 block w-full border border-gray-300 rounded-md p-2"
              rows={3}
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Status</label>
              <select
                value={status}
                onChange={(e) => setStatus(e.target.value)}
                className="mt-1 block w-full border border-gray-300 rounded-md p-2"
              >
                <option value="to-do">To Do</option>
                <option value="in-progress">In Progress</option>
                <option value="completed">Completed</option>
                <option value="archived">Archived</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700">Priority</label>
              <select
                value={priority}
                onChange={(e) => setPriority(e.target.value)}
                className="mt-1 block w-full border border-gray-300 rounded-md p-2"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Due Date</label>
            <input
              type="datetime-local"
              value={dueDate}
              onChange={(e) => setDueDate(e.target.value)}
              className="mt-1 block w-full border border-gray-300 rounded-md p-2"
            />
          </div>

          <div className="flex space-x-2">
            <button
              onClick={handleSave}
              className="bg-green-500 hover:bg-green-700 text-white py-2 px-4 rounded"
            >
              Save Changes
            </button>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          {task.description && (
            <div>
              <h3 className="text-sm font-medium text-gray-500">Description</h3>
              <p className="text-gray-800">{task.description}</p>
            </div>
          )}

          <div className="grid grid-cols-2 gap-4">
            <div>
              <h3 className="text-sm font-medium text-gray-500">Status</h3>
              <p className="text-gray-800 capitalize">{task.status.replace('-', ' ')}</p>
            </div>
            <div>
              <h3 className="text-sm font-medium text-gray-500">Priority</h3>
              <p className={`text-gray-800 capitalize ${priority === 'urgent' ? 'text-red-600' : ''}`}>
                {task.priority}
              </p>
            </div>
          </div>

          {task.dueDate && (
            <div>
              <h3 className="text-sm font-medium text-gray-500">Due Date</h3>
              <p className="text-gray-800">
                {new Date(task.dueDate).toLocaleString()}
              </p>
            </div>
          )}
        </div>
      )}

      {/* Reminder Section */}
      <div className="mt-6 pt-6 border-t border-gray-200">
        <h3 className="text-lg font-semibold text-gray-800 mb-3">Set Reminder</h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Reminder Time</label>
            <input
              type="datetime-local"
              value={reminderTime}
              onChange={(e) => setReminderTime(e.target.value)}
              className="mt-1 block w-full border border-gray-300 rounded-md p-2"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700">Method</label>
            <select
              value={reminderMethod}
              onChange={(e) => setReminderMethod(e.target.value)}
              className="mt-1 block w-full border border-gray-300 rounded-md p-2"
            >
              <option value="email">Email</option>
              <option value="push_notification">Push Notification</option>
              <option value="sms">SMS</option>
            </select>
          </div>
        </div>
        
        <button
          onClick={handleSetReminder}
          className="mt-4 bg-blue-500 hover:bg-blue-700 text-white py-2 px-4 rounded"
        >
          Set Reminder
        </button>
      </div>
    </div>
  );
};

export default TaskDetail;