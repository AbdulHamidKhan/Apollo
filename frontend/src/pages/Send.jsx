import React, { useState } from 'react';
import { transferService } from '../services/api';
import { v4 as uuidv4 } from 'uuid';
import { useNavigate } from 'react-router-dom';

export default function Send() {
  const [recipient, setRecipient] = useState('');
  const [amount, setAmount] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  // Store idempotency key in state so it remains same for a single intent even if we retry
  const [idempotencyKey] = useState(uuidv4());
  const navigate = useNavigate();

  const handleSend = async (e) => {
    e.preventDefault();
    if (loading) return;
    setLoading(true);
    setError('');
    
    // Convert to paisa
    const amountPaisa = Math.round(parseFloat(amount) * 100);

    try {
      await transferService.sendMoney({
        to_phone_or_username: recipient,
        amount: amountPaisa,
        idempotency_key: idempotencyKey
      });
      setSuccess(true);
      setTimeout(() => navigate('/history'), 2000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Transfer failed');
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <div className="bg-green-50 border-l-4 border-green-400 p-4 rounded text-center">
        <p className="text-green-700 font-bold text-lg">Money Sent Successfully!</p>
        <p className="text-green-600 mt-2">Redirecting to history...</p>
      </div>
    );
  }

  return (
    <div className="max-w-md mx-auto bg-white p-8 shadow rounded-lg">
      <h2 className="text-2xl font-bold mb-6 text-gray-900">Send Money</h2>
      <form onSubmit={handleSend} className="space-y-4">
        {error && <div className="bg-red-50 text-red-700 p-3 rounded text-sm">{error}</div>}
        
        <div>
          <label className="block text-sm font-medium text-gray-700">Recipient Phone or Email</label>
          <input 
            type="text" 
            required 
            className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
            value={recipient}
            onChange={(e) => setRecipient(e.target.value)}
          />
        </div>
        
        <div>
          <label className="block text-sm font-medium text-gray-700">Amount (৳)</label>
          <input 
            type="number" 
            step="0.01" 
            min="0.01"
            required 
            className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3 focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
          />
        </div>

        <button 
          type="submit" 
          disabled={loading}
          className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-blue-400"
        >
          {loading ? 'Processing...' : 'Send'}
        </button>
      </form>
    </div>
  );
}
