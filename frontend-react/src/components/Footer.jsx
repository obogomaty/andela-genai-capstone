import React from "react";

export default function Footer() {
  return (
    <footer className='app-footer'>
      <div className='container footer-inner'>
        <small>© {new Date().getFullYear()} Study Notes AI</small>
        <div>
          <a href='#'>Privacy</a>
          <a href='#'>Terms</a>
        </div>
      </div>
    </footer>
  );
}
