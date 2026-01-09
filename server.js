const express = require('express');
const fs = require('fs');
const app = express();

app.use(express.json());

const WHITELIST_FILE = './whitelist.json';
const SECRET_KEY = 'thebesthwidcontrolfromordexchat'; // ИЗМЕНИ ЭТО!

// Инициализация файла
if (!fs.existsSync(WHITELIST_FILE)) {
  fs.writeFileSync(WHITELIST_FILE, JSON.stringify({
    users: ["pppoper", "yanamirey"]
  }));
}

// Получить вайтлист (публичный)
app.get('/whitelist', (req, res) => {
  try {
    const data = JSON.parse(fs.readFileSync(WHITELIST_FILE, 'utf8'));
    res.json(data);
  } catch (error) {
    res.status(500).json({ error: 'Failed to read whitelist' });
  }
});

// Добавить ник
app.post('/add', (req, res) => {
  const { key, nickname } = req.body;
  
  if (key !== SECRET_KEY) {
    return res.status(403).json({ error: 'Invalid key' });
  }
  
  if (!nickname) {
    return res.status(400).json({ error: 'Nickname required' });
  }
  
  try {
    const data = JSON.parse(fs.readFileSync(WHITELIST_FILE, 'utf8'));
    const nick = nickname.toLowerCase();
    
    if (data.users.includes(nick)) {
      return res.json({ success: false, message: 'Already in whitelist' });
    }
    
    data.users.push(nick);
    fs.writeFileSync(WHITELIST_FILE, JSON.stringify(data, null, 2));
    res.json({ success: true, message: `Added ${nickname}` });
  } catch (error) {
    res.status(500).json({ error: 'Failed to update whitelist' });
  }
});

// Удалить ник
app.post('/remove', (req, res) => {
  const { key, nickname } = req.body;
  
  if (key !== SECRET_KEY) {
    return res.status(403).json({ error: 'Invalid key' });
  }
  
  if (!nickname) {
    return res.status(400).json({ error: 'Nickname required' });
  }
  
  try {
    const data = JSON.parse(fs.readFileSync(WHITELIST_FILE, 'utf8'));
    const nick = nickname.toLowerCase();
    
    const index = data.users.indexOf(nick);
    if (index === -1) {
      return res.json({ success: false, message: 'Not in whitelist' });
    }
    
    data.users.splice(index, 1);
    fs.writeFileSync(WHITELIST_FILE, JSON.stringify(data, null, 2));
    res.json({ success: true, message: `Removed ${nickname}` });
  } catch (error) {
    res.status(500).json({ error: 'Failed to update whitelist' });
  }
});

// Список всех ников
app.post('/list', (req, res) => {
  const { key } = req.body;
  
  if (key !== SECRET_KEY) {
    return res.status(403).json({ error: 'Invalid key' });
  }
  
  try {
    const data = JSON.parse(fs.readFileSync(WHITELIST_FILE, 'utf8'));
    res.json({ users: data.users, count: data.users.length });
  } catch (error) {
    res.status(500).json({ error: 'Failed to read whitelist' });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`API running on port ${PORT}`);
});
