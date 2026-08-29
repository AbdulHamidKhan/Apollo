import React, { useEffect, useState } from 'react';
import { authService, historyService } from '../services/api';
import { Link } from 'react-router-dom';
import { Send, Inbox } from 'lucide-react';

export default function Dashboard() {
  const [user, setUser] = useState(null);
  const [balance, setBalance] = useState(0);
  const [recentTx, setRecentTx] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [userRes, balRes, histRes] = await Promise.all([
          authService.getCurrentUser(),
          authService.getBalance(),
          historyService.getHistory(5, 0)
        ]);
        setUser(userRes.data);
        setBalance(balRes.data.balance_cache);
        setRecentTx(histRes.data.items);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) return <div className="text-center mt-10">Loading...</div>;

  return (
    <div className="space-y-6">
      <div className="bg-white overflow-hidden shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6 text-center">
          <h3 className="text-lg leading-6 font-medium text-gray-900">Current Balance</h3>
          <div className="mt-2 text-4xl font-extrabold text-blue-600">
            ৳{(balance / 100).toFixed(2)}
          </div>
          <p className="mt-1 text-sm text-gray-500">Welcome, {user?.name}</p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <Link to="/send" className="bg-white p-6 shadow rounded-lg text-center hover:bg-gray-50 flex flex-col items-center justify-center">
          <Send className="h-8 w-8 text-blue-500 mb-2" />
          <span className="font-medium">Send Money</span>
        </Link>
        <Link to="/requests" className="bg-white p-6 shadow rounded-lg text-center hover:bg-gray-50 flex flex-col items-center justify-center">
          <Inbox className="h-8 w-8 text-purple-500 mb-2" />
          <span className="font-medium">Requests</span>
        </Link>
      </div>

      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <div className="px-4 py-5 border-b border-gray-200 sm:px-6 flex justify-between items-center">
          <h3 className="text-lg leading-6 font-medium text-gray-900">Recent Transactions</h3>
          <Link to="/history" className="text-sm text-blue-600 hover:text-blue-500">View all</Link>
        </div>
        <ul className="divide-y divide-gray-200">
          {recentTx.length === 0 ? (
            <li className="px-4 py-4 sm:px-6 text-gray-500 text-center">No recent transactions.</li>
          ) : (
            recentTx.map(tx => (
              <li key={tx.id} className="px-4 py-4 sm:px-6 flex justify-between items-center">
                <div>
                  <p className="text-sm font-medium text-gray-900 capitalize">{tx.type}</p>
                  <p className="text-sm text-gray-500">{new Date(tx.created_at).toLocaleDateString()}</p>
                </div>
                <div className={`text-sm font-semibold ${tx.from_account_id === user?.account?.id ? 'text-red-600' : 'text-green-600'}`}>
                  {tx.from_account_id === user?.account?.id ? '-' : '+'}৳{(tx.amount / 100).toFixed(2)}
                </div>
              </li>
            ))
          )}
        </ul>
      </div>
    </div>
  );
}
