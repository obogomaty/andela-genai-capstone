import * as React from "react";
import Button from "@mui/material/Button";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { createTheme, ThemeProvider, CssBaseline } from "@mui/material";
import Header from "./components/Header";
import Footer from "./components/Footer";
import Auth from "./components/Auth";
import "./App.css";

// Create a MUI theme that aligns with CSS variables
const theme = createTheme({
  palette: {
    mode: "dark",
    background: {
      default: "#0b0f14",
      paper: "#0f1720",
    },
    primary: {
      main: "#6dd3ff",
    },
    text: {
      primary: "#e6eef8",
      secondary: "#9aa4b2",
    },
  },
  typography: {
    fontFamily:
      '"Alan Sans", Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial',
  },
});

function Home() {
  return <main className='app-main'></main>;
}

function Docs() {
  return (
    <main className='app-main'>
      <h2>Docs</h2>
      <p>Documentation and resources will be here.</p>
    </main>
  );
}

export default function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <div className='app-root'>
        <BrowserRouter>
          <Header />

          <Routes>
            {/* <Route path='/' element={<Home />} /> */}
            <Route path='/docs' element={<Docs />} />
            <Route path='/' element={<Auth />} />
          </Routes>

          <Footer />
        </BrowserRouter>
      </div>
    </ThemeProvider>
  );
}
