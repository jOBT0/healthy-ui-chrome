import React from 'react'
import { MemoryRouter as Router, Routes, Route } from "react-router-dom";

import Main from "./Main";
import Page1 from "./Page1";

const App = () => {
  return (
    <Router>
      <Routes>
        <Route index path="/" element={<Main />} />
        <Route path="/page1" element={<Page1 />} />
      </Routes>
    </Router>
  )
}

export default App;