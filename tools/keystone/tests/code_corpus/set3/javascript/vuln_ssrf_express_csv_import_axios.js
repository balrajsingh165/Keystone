const express = require('express');
const axios = require('axios');
const { parse } = require('csv-parse/sync');

const router = express.Router();

class ContactImporter {
  constructor(http) {
    this.http = http;
  }

  async loadRows(location) {
    const response = await this.http.get(location, { responseType: 'text', timeout: 10000, maxContentLength: 5 * 1024 * 1024 });
    return parse(response.data, { columns: true, skip_empty_lines: true });
  }
}

const importer = new ContactImporter(axios.create());

router.post('/contacts/import', async (req, res) => {
  const { sourceUrl, listId } = req.body;
  try {
    const rows = await importer.loadRows(sourceUrl);
    res.status(202).json({ listId, received: rows.length, sample: rows.slice(0, 3) });
  } catch (err) {
    res.status(502).json({ error: `could not load contacts: ${err.message}` });
  }
});

module.exports = router;
