import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { authService } from '../services/api';
import { LogOut, Home, Send, Inbox, Clock } from 'lucide-react';

export default function Navbar() {
  const navigate = useNavigate();

  const handleLogout = () => {
    authService.logout();
    navigate('/login');
  };

  return (
    <nav className="bg-white shadow">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex">
            <div className="flex-shrink-0 flex items-center font-bold text-xl text-blue-600">
              Apollo Money
            </div>
            <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
              <Link to="/" className="text-gray-900 inline-flex items-center px-1 pt-1 border-b-2 border-transparent hover:border-gray-300 text-sm font-medium">
                <Home className="w-4 h-4 mr-1" /> Dashboard
              </Link>
              <Link to="/send" className="text-gray-500 hover:text-gray-900 inline-flex items-center px-1 pt-1 border-b-2 border-transparent hover:border-gray-300 text-sm font-medium">
                <Send className="w-4 h-4 mr-1" /> Send
              </Link>
              <Link to="/requests" className="text-gray-500 hover:text-gray-900 inline-flex items-center px-1 pt-1 border-b-2 border-transparent hover:border-gray-300 text-sm font-medium">
                <Inbox className="w-4 h-4 mr-1" /> Requests
              </Link>
              <Link to="/history" className="text-gray-500 hover:text-gray-900 inline-flex items-center px-1 pt-1 border-b-2 border-transparent hover:border-gray-300 text-sm font-medium">
                <Clock className="w-4 h-4 mr-1" /> History
              </Link>
            </div>
          </div>
          <div className="flex items-center">
            <button onClick={handleLogout} className="text-gray-500 hover:text-gray-900 flex items-center">
              <LogOut className="w-5 h-5 mr-1" /> Logout
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}
