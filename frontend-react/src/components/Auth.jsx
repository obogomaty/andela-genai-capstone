import React, { useState } from "react";
import { Box, Button, TextField, Divider, Typography } from "@mui/material";

export default function Auth() {
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");

  function sendLoginLink() {
    // placeholder - replace with real API call
    console.log("send login link to", email);
    alert(`Send login link to ${email}`);
  }

  function verifyToken() {
    console.log("verify token", token);
    alert(`Verify token ${token}`);
  }

  return (
    <div className='auth-page'>
      <aside className='auth-sidebar'>
        <div className='auth-sidebar-inner'>
          <Typography variant='h6' gutterBottom sx={{ fontWeight: 700 }}>
            Welcome to the
            <br />
            Future of Learning
          </Typography>

          <Button variant='outlined' size='small' className='auth-cta'>
            Sign in
          </Button>
        </div>
      </aside>

      <main className='auth-main'>
        <div className='auth-content'>
          <Box sx={{ display: "flex", alignItems: "center", gap: 2, mb: 2 }}>
            <Typography variant='h3' sx={{ fontWeight: 800 }}>
              Study Notes AI
            </Typography>
            <div className='logo-placeholder' aria-hidden />
          </Box>

          <Typography variant='body1' sx={{ color: "var(--muted)", mb: 3, textAlign: "left" }}>
            Experience AI-powered learning
          </Typography>

          <Typography variant='h5' sx={{ fontWeight: 700, mb: 1, textAlign: "left" }}>
            Sign in
          </Typography>

          <Box component='form' className='auth-form' onSubmit={(e) => e.preventDefault()}>
            <TextField
              variant='filled'
              fullWidth
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              InputProps={{ disableUnderline: true }}
              className='auth-input'
              size='small'
              label='Email'
            />
            <Button variant='outlined' onClick={sendLoginLink} sx={{ mt: 1 }} className='ghost-btn'>
              Send login link
            </Button>
          </Box>

          <Divider sx={{ my: 4, borderColor: "rgba(255,255,255,0.04)" }} />

          <Typography variant='h6' sx={{ fontWeight: 700, mb: 1, textAlign: "left" }}>
            Verify token
          </Typography>

          <Box component='form' className='auth-form' onSubmit={(e) => e.preventDefault()}>
            <TextField
              variant='filled'
              fullWidth
              value={token}
              onChange={(e) => setToken(e.target.value)}
              InputProps={{ disableUnderline: true }}
              className='auth-input'
              size='small'
              label='Token'
            />
            <Button variant='outlined' onClick={verifyToken} sx={{ mt: 1 }} className='ghost-btn'>
              Verify and Sign in
            </Button>
          </Box>
        </div>
      </main>
    </div>
  );
}
