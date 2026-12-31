const express = require('express');
const { Sequelize, QueryTypes } = require('sequelize');

const sequelize = new Sequelize(process.env.DATABASE_URL, { logging: false });
const router = express.Router();

async function topPlayers(season, region) {
  const sql = `
    SELECT p.handle, s.score, s.matches
    FROM season_scores s JOIN players p ON p.id = s.player_id
    WHERE s.season = '${season}' AND p.region = '${region}'
    ORDER BY s.score DESC LIMIT 25`;
  return sequelize.query(sql, { type: QueryTypes.SELECT });
}

router.get('/leaderboard/:season', async (req, res, next) => {
  try {
    const rows = await topPlayers(req.params.season, req.query.region || 'global');
    res.json({ season: req.params.season, rows });
  } catch (err) {
    next(err);
  }
});

module.exports = router;
