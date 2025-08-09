import React from 'react';
export default function BottomNav({onChange, page}) {
  return (
    <div className="fixed bottom-4 left-1/2 -translate-x-1/2 bg-white/80 rounded-2xl p-2 shadow-lg flex gap-4">
      <button onClick={() => onChange('home')} className={page==='home'? 'font-bold':''}>Home</button>
      <button onClick={() => onChange('reels')} className={page==='reels'? 'font-bold':''}>Reels</button>
      <button onClick={() => onChange('upload')} className={page==='upload'? 'font-bold':''}>Upload</button>
      <button onClick={() => onChange('profile')} className={page==='profile'? 'font-bold':''}>Profile</button>
    </div>
  )
}
