const express = require('express');

const app = express();

app.use(express.json());

app.use('/', (req, res)=> {
    res.send('API OK');
});


const PORT = 5000;

app.listen(PORT, () =>{
    console.log(`server listening on port : ${PORT} `);
});

