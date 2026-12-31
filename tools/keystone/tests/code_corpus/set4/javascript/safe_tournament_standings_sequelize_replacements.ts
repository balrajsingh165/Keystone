import { Controller, Get, Injectable, Param, Query } from '@nestjs/common';
import { QueryTypes, Sequelize } from 'sequelize';

@Injectable()
export class StandingsService {
  constructor(private readonly sequelize: Sequelize) {}

  findStandings(tournament: string, division: string) {
    return this.sequelize.query(
      `SELECT t.name, s.wins, s.losses
         FROM standings s JOIN teams t ON t.id = s.team_id
        WHERE s.tournament_slug = :tournament AND t.division = :division
        ORDER BY s.wins DESC`,
      { replacements: { tournament, division }, type: QueryTypes.SELECT },
    );
  }
}

@Controller('tournaments')
export class StandingsController {
  constructor(private readonly standings: StandingsService) {}

  @Get(':slug/standings')
  list(@Param('slug') slug: string, @Query('division') division = 'open') {
    return this.standings.findStandings(slug, division);
  }
}
