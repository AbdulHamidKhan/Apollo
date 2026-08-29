import React, { useEffect, useState } from 'react';
import { requestService, authService } from '../services/api';

export default function Requests() {
  const [requests, setRequests] = useState([]);
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  
  // New request form state
  const [showNew, setShowNew] = useState(false);
  const [reqPayer, setReqPayer] = useState('');
  const [reqAmount, setReqAmount] = useState('');
  const [reqError, setReqError] = useState('');
  const [reqLoading, setReqLoading] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [userRes, reqRes] = await Promise.all([
        authService.getCurrentUser(),
        requestService.getRequests()
      ]);
      setUser(userRes.data);
      setRequests(reqRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateRequest = async (e) => {
    e.preventDefault();
    setReqLoading(true);
    setReqError('');
    try {
      const amountPaisa = Math.round(parseFloat(reqAmount) * 100);
      await requestService.createRequest({ payer_phone_or_email: reqPayer, amount: amountPaisa });
      setShowNew(false);
      setReqPayer('');
      setReqAmount('');
      fetchData(); // Refresh list
    } catch (err) {
      setReqError(err.response?.data?.detail || 'Failed to create request');
    } finally {
      setReqLoading(false);
    }
  };

  const handleAction = async (id, action) => {
    try {
      if (action === 'accept') {
        await requestService.acceptRequest(id);
      } else {
        await requestService.declineRequest(id);
      }
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Action failed');
    }
  };

  if (loading) return <div className="text-center mt-10">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-900">Money Requests</h2>
        <button 
          onClick={() => setShowNew(!showNew)}
          className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700"
        >
          {showNew ? 'Cancel' : 'New Request'}
        </button>
      </div>

      {showNew && (
        <div className="bg-white p-6 shadow rounded-lg max-w-md">
          <form onSubmit={handleCreateRequest} className="space-y-4">
            {reqError && <div className="text-red-600 text-sm">{reqError}</div>}
            <div>
              <label className="block text-sm font-medium text-gray-700">Request from (Email/Phone)</label>
              <input type="text" required value={reqPayer} onChange={e => setReqPayer(e.target.value)} className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Amount (৳)</label>
              <input type="number" step="0.01" min="0.01" required value={reqAmount} onChange={e => setReqAmount(e.target.value)} className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm py-2 px-3" />
            </div>
            <button type="submit" disabled={reqLoading} className="w-full bg-blue-600 text-white py-2 rounded-md hover:bg-blue-700 disabled:bg-blue-400">
              {reqLoading ? 'Sending...' : 'Send Request'}
            </button>
          </form>
        </div>
      )}

      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <ul className="divide-y divide-gray-200">
          {requests.length === 0 && <li className="p-4 text-gray-500 text-center">No requests found.</li>}
          {requests.map(req => {
            const isIncoming = req.payer_id === user?.id;
            return (
              <li key={req.id} className="p-4 sm:px-6 flex justify-between items-center">
                <div>
                  <p className="font-medium text-gray-900">
                    {isIncoming ? 'Incoming request' : 'Outgoing request'}
                  </p>
                  <p className="text-sm text-gray-500">Amount: ৳{(req.amount / 100).toFixed(2)}</p>
                  <p className="text-sm text-gray-500 capitalize">Status: {req.status}</p>
                </div>
                {isIncoming && req.status === 'pending' && (
                  <div className="space-x-2">
                    <button onClick={() => handleAction(req.id, 'accept')} className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700">Accept</button>
                    <button onClick={() => handleAction(req.id, 'decline')} className="bg-red-600 text-white px-3 py-1 rounded text-sm hover:bg-red-700">Decline</button>
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}
