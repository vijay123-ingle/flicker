import React from 'react';
import Home from './pages/Home';
import Reels from './pages/Reels';
import Upload from './pages/Upload';
import Profile from './pages/Profile';
import BottomNav from './components/BottomNav';

export default function App(){
  const [page, setPage] = React.useState('home');
  return (
    <div className="min-h-screen flex flex-col">
      <div className="flex-1">
        {page === 'home' && <Home />}
        {page === 'reels' && <Reels />}
        {page === 'upload' && <Upload />}
        {page === 'profile' && <Profile />}
      </div>
      <BottomNav onChange={setPage} page={page} />
    </div>
  );
}
