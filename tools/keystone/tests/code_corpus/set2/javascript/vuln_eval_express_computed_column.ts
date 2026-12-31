import express, { Request, Response } from 'express';

const router = express.Router();

interface Row {
  units: number;
  price: number;
  discount: number;
}

function compileFormula(source: string): (row: Row) => number {
  return new Function('row', `with (row) { return ${source}; }`) as (row: Row) => number;
}

router.post('/reports/computed-column', (req: Request, res: Response) => {
  const { formula, rows } = req.body as { formula: string; rows: Row[] };
  const compute = compileFormula(formula);
  const values = rows.map((row) => compute(row));
  res.json({ values });
});

export default router;
