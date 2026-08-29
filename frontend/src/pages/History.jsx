import React, { useEffect, useState } from 'react';
import { historyService, authService } from '../services/api';

export default function History() {
  const [history, setHistory] = useState([]);
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [userRes, histRes] = await Promise.all([
          authService.getCurrentUser(),
          historyService.getHistory(50, 0)
        ]);
        setUser(userRes.data);
        setHistory(histRes.data.items);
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
    <div className="bg-white shadow overflow-hidden sm:rounded-lg">
      <div className="px-4 py-5 sm:px-6">
        <h3 className="text-lg leading-6 font-medium text-gray-900">Transaction History</h3>
      </div>
      <div className="border-t border-gray-200">
        <ul className="divide-y divide-gray-200">
          {history.length === 0 ? (
            <li className="px-4 py-4 sm:px-6 text-gray-500 text-center">No transactions yet.</li>
          ) : (
            history.map(tx => {
              const isSender = tx.from_account_id === user?.account?.id;
              return (
                <li key={tx.id} className="px-4 py-4 sm:px-6 flex justify-between items-center">
                  <div>
                    <p className="text-sm font-medium text-gray-900 capitalize">
                      {tx.type} - {tx.status}
                    </p>
                    <p className="text-sm text-gray-500">
                      ID: {tx.id} | {new Date(tx.created_at).toLocaleString()}
                    </p>
                  </div>
                  <div className={`text-lg font-bold ${isSender ? 'text-red-600' : 'text-green-600'}`}>
                    {isSender ? '-' : '+'}৳{(tx.amount / 100).toFixed(2)}
                  </div>
                </li>
              );
            })
          )}
        </ul>
      </div>
    </div>
  );
}
