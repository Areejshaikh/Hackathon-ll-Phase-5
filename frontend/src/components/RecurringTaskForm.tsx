import React, { useState } from 'react';

interface RecurringTaskFormProps {
  onSubmit: (taskData: any) => void;
}

const RecurringTaskForm: React.FC<RecurringTaskFormProps> = ({ onSubmit }) => {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [patternType, setPatternType] = useState('daily');
  const [interval, setInterval] = useState(1);
  const [daysOfWeek, setDaysOfWeek] = useState<number[]>([]);
  const [dayOfMonth, setDayOfMonth] = useState(1);
  const [endDate, setEndDate] = useState<string>('');
  const [occurrences, setOccurrences] = useState<number | null>(null);

  const handleDayToggle = (day: number) => {
    if (daysOfWeek.includes(day)) {
      setDaysOfWeek(daysOfWeek.filter(d => d !== day));
    } else {
      setDaysOfWeek([...daysOfWeek, day]);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    const recurrencePattern = {
      pattern_type: patternType,
      interval,
      ...(patternType === 'weekly' && { days_of_week: daysOfWeek }),
      ...(patternType === 'monthly' && { day_of_month: dayOfMonth }),
      ...(endDate && { end_date: endDate }),
      ...(occurrences !== null && { occurrences })
    };

    const taskData = {
      title,
      description,
      recurrence_pattern: recurrencePattern
    };

    onSubmit(taskData);
  };

  return (
    <div className="max-w-md mx-auto bg-white p-6 rounded-lg shadow-md">
      <h2 className="text-xl font-bold mb-4">Create Recurring Task</h2>
      
      <form onSubmit={handleSubmit}>
        <div className="mb-4">
          <label htmlFor="title" className="block text-sm font-medium text-gray-700">
            Task Title *
          </label>
          <input
            type="text"
            id="title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="mt-1 block w-full border border-gray-300 rounded-md p-2"
            required
          />
        </div>

        <div className="mb-4">
          <label htmlFor="description" className="block text-sm font-medium text-gray-700">
            Description
          </label>
          <textarea
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="mt-1 block w-full border border-gray-300 rounded-md p-2"
            rows={3}
          />
        </div>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700">
            Recurrence Pattern
          </label>
          
          <select
            value={patternType}
            onChange={(e) => setPatternType(e.target.value)}
            className="mt-1 block w-full border border-gray-300 rounded-md p-2"
          >
            <option value="daily">Daily</option>
            <option value="weekly">Weekly</option>
            <option value="monthly">Monthly</option>
            <option value="yearly">Yearly</option>
            <option value="custom">Custom</option>
          </select>
        </div>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700">
            Interval
          </label>
          <input
            type="number"
            min="1"
            value={interval}
            onChange={(e) => setInterval(parseInt(e.target.value))}
            className="mt-1 block w-full border border-gray-300 rounded-md p-2"
          />
          <p className="text-xs text-gray-500 mt-1">Repeat every X units (e.g., every 2 days)</p>
        </div>

        {patternType === 'weekly' && (
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700">
              Days of Week
            </label>
            <div className="grid grid-cols-7 gap-2">
              {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map((day, index) => (
                <button
                  key={index}
                  type="button"
                  onClick={() => handleDayToggle(index)}
                  className={`py-2 px-1 text-xs rounded ${
                    daysOfWeek.includes(index)
                      ? 'bg-blue-500 text-white'
                      : 'bg-gray-200 text-gray-700'
                  }`}
                >
                  {day}
                </button>
              ))}
            </div>
          </div>
        )}

        {patternType === 'monthly' && (
          <div className="mb-4">
            <label htmlFor="dayOfMonth" className="block text-sm font-medium text-gray-700">
              Day of Month
            </label>
            <input
              type="number"
              id="dayOfMonth"
              min="1"
              max="31"
              value={dayOfMonth}
              onChange={(e) => setDayOfMonth(parseInt(e.target.value))}
              className="mt-1 block w-full border border-gray-300 rounded-md p-2"
            />
          </div>
        )}

        <div className="mb-4">
          <label htmlFor="endDate" className="block text-sm font-medium text-gray-700">
            End Date (optional)
          </label>
          <input
            type="date"
            id="endDate"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="mt-1 block w-full border border-gray-300 rounded-md p-2"
          />
        </div>

        <div className="mb-4">
          <label htmlFor="occurrences" className="block text-sm font-medium text-gray-700">
            Number of Occurrences (optional)
          </label>
          <input
            type="number"
            id="occurrences"
            min="1"
            value={occurrences || ''}
            onChange={(e) => setOccurrences(e.target.value ? parseInt(e.target.value) : null)}
            className="mt-1 block w-full border border-gray-300 rounded-md p-2"
          />
        </div>

        <button
          type="submit"
          className="w-full bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded"
        >
          Create Recurring Task
        </button>
      </form>
    </div>
  );
};

export default RecurringTaskForm;