"""
FIFA World Cup SQL Server loading script

     Author: Daniel Vazquez
    
Description: Relational database ingestion script that reads staged FIFA World
             Cup that reads staged FIFA World Cup CSV datasets, enforces strict
             relational schemas via SQLAlchemy, and bulk-loads the data into a
             local Microsoft SQL Server instance. It manages table creation,
             validates foreign key dependencies across parent and child tables,
             and handles SQL Server-specific identity and data type constraints
             during insertion.
    
Instructions: 1. Ensure Microsoft SQL Server is installed and running locally.
              2. Install required Python packages: pandas, sqlalchemy, pyodbc.
              3. Place the FIFA World Cup CSV files in the 'csv_files'
                 directory.
              4. In the to_sql function (line 64), update the 'server'
                 variable to match your SQL Server instance name.
              5. Run the script using Python 3.9 or higher.

      To do: > Build in Amazon RDS support.
"""

# -----------------------------------------------------------------------------

# Import libraries
import sqlalchemy as sa
import pandas as pd
import time
import os

def main():

    # Define dataset storage
    rosters_ds = []
    groups_ds = []
    matches_ds = []
    tournament_df = []
    teams_df = []
    players_df =[]

    # Start program timer
    time_start = time.perf_counter()

    # Read csv's --------------------------------------------------------------

    rosters_ds, groups_ds, matches_ds, tournament_df, teams_df, players_df = \
        read_csv_data(rosters_ds, groups_ds, matches_ds, tournament_df, teams_df, players_df)

    # SQL Server integration --------------------------------------------------

    to_sql(rosters_ds, groups_ds, matches_ds, tournament_df, teams_df, players_df)

    # -------------------------------------------------------------------------

    print('Done')

    # Finish timer
    time_end = time.perf_counter()
    print(f'Elapsed time: {time_end - time_start:0.4f} seconds')

def read_csv_data(rosters_ds, groups_ds, matches_ds, tournament_df, teams_df, players_df):

    # Define path where to grab the csv's from
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_folder = 'csv_files'
    csv_path = os.path.join(script_dir, csv_folder)

    rosters_ds = pd.read_csv(os.path.join(csv_path,'FIFA_wc_players.csv'))
    groups_ds = pd.read_csv(os.path.join(csv_path,'FIFA_wc_groups.csv'))
    matches_ds = pd.read_csv(os.path.join(csv_path,'FIFA_wc_matches.csv'))

    tournament_df = pd.read_csv(os.path.join(csv_path,'FIFA_wc_tournaments_master.csv'))
    teams_df = pd.read_csv(os.path.join(csv_path,'FIFA_wc_teams_master.csv'))
    players_df = pd.read_csv(os.path.join(csv_path,'FIFA_wc_players_master.csv'))

    print('csv files loaded')

    return rosters_ds, groups_ds, matches_ds, tournament_df, teams_df, players_df

def to_sql(rosters_ds, groups_ds, matches_ds, tournament_df, teams_df, players_df):

    db_name = 'FIFAWCDB'
    server = 'localhost\\SQLEXPRESS'  # Update this to your SQL Server instance name
    metadata_obj = sa.MetaData()

    master_url = f'mssql+pyodbc://@{server}/master?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes'
    engine = sa.create_engine(master_url, isolation_level='AUTOCOMMIT')

    with engine.connect() as conn: # Connect to the server
        print('Connection Secured...')

        # Create db
        conn.execute(sa.text(
            f'DROP DATABASE IF EXISTS {db_name}; CREATE DATABASE {db_name}'
        )) 
        print(f'Database {db_name} created...')

    db_url = f'mssql+pyodbc://@{server}/{db_name}?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes'
    engine = sa.create_engine(db_url)

    # Create master tournaments table
    tournaments_mt = sa.Table('Tournaments_Master', metadata_obj,
        sa.Column('Tournament_ID', sa.CHAR(6), primary_key = True),
        sa.Column('Year', sa.INT, nullable = False),
        sa.Column('Host', sa.VARCHAR(20), nullable = False))
    print('Tournaments_Master table created...')

    # Create master teams table
    teams_mt = sa.Table('Teams_Master', metadata_obj,
        sa.Column('Team_ID', sa.VARCHAR(4), primary_key = True),
        sa.Column('Team', sa.VARCHAR(30), nullable = False))
    print('Teams_Master table created...')
    
    # Create master players table
    players_mt = sa.Table('Players_Master', metadata_obj,
        sa.Column('Player_ID', sa.VARCHAR(30), primary_key = True),            
        sa.Column('Player', sa.VARCHAR(100), nullable = False),
        sa.Column('Country', sa.VARCHAR(30), nullable = False),
        sa.Column('DOB', sa.DATE, nullable = True))
    print('Players_Master table created...')

    #"""# Create main rosters table
    rosters = sa.Table('Rosters',metadata_obj,
        sa.Column('Player_ID', sa.VARCHAR(30), sa.ForeignKey(players_mt.c.Player_ID), primary_key=True),
        sa.Column('Tournament_ID', sa.CHAR(6), sa.ForeignKey(tournaments_mt.c.Tournament_ID), primary_key=True),
        sa.Column('Team_ID', sa.VARCHAR(4), sa.ForeignKey(teams_mt.c.Team_ID)),
        sa.Column('Tournament', sa.VARCHAR(30), nullable = False),
        sa.Column('Player', sa.VARCHAR(100), nullable = False),
        sa.Column('No.', sa.VARCHAR(3), nullable = False),
        sa.Column('Pos.', sa.CHAR(2), nullable = False),
        sa.Column('Captain', sa.VARCHAR(5), nullable = False),
        sa.Column('Club', sa.VARCHAR(100), nullable = False),
        sa.Column('Country', sa.VARCHAR(30), nullable = False),
        sa.Column('Caps', sa.INTEGER, nullable = False),
        sa.Column('DOB', sa.DATE, nullable = True),
        sa.Column('Age', sa.INTEGER, nullable = True),
        sa.Column('Goals', sa.INTEGER, nullable = True))
    print('Rosters table created...')

    # Create main matches table
    matches = sa.Table('Matches', metadata_obj,
        sa.Column('Match_ID', sa.INTEGER, primary_key = True, autoincrement = False),
        sa.Column('Tournament_ID', sa.CHAR(6), sa.ForeignKey(tournaments_mt.c.Tournament_ID)),
        sa.Column('HomeTeam_ID', sa.VARCHAR(4), sa.ForeignKey(teams_mt.c.Team_ID)),
        sa.Column('AwayTeam_ID', sa.VARCHAR(4), sa.ForeignKey(teams_mt.c.Team_ID)),
        sa.Column('Winner_ID', sa.VARCHAR(4), sa.ForeignKey(teams_mt.c.Team_ID)),
        sa.Column('Tournament', sa.VARCHAR(30), nullable = False),
        sa.Column('Stage', sa.VARCHAR(20), nullable = False),
        sa.Column('Group', sa.VARCHAR(10), nullable = True),
        sa.Column('HomeTeam', sa.VARCHAR(30), nullable = False),
        sa.Column('AwayTeam', sa.VARCHAR(30), nullable = False),
        sa.Column('Score', sa.VARCHAR(30), nullable = False),
        sa.Column('HomeScore', sa.INTEGER, nullable = True),
        sa.Column('AwayScore', sa.INTEGER, nullable = True),
        sa.Column('ExtraTime', sa.VARCHAR(5), nullable = True),
        sa.Column('GoldenGoal', sa.VARCHAR(5), nullable = False),
        sa.Column('Penalties', sa.VARCHAR(5), nullable = True),
        sa.Column('HomePKs', sa.INTEGER, nullable = True),
        sa.Column('AwayPKs', sa.INTEGER, nullable = True),
        sa.Column('Winner', sa.VARCHAR(30), nullable = True),
        sa.Column('Referee', sa.VARCHAR(50), nullable = True),
        sa.Column('Venue', sa.VARCHAR(100), nullable = True),
        sa.Column('City', sa.VARCHAR(100), nullable = True),
        sa.Column('Attendance', sa.INTEGER, nullable = True),
        sa.Column('Date', sa.DATE, nullable = False),
        sa.Column('Time', sa.TIME, nullable = True))
    print('Matches table created...')

    # Create main groups table
    groups = sa.Table('Groups', metadata_obj,
        sa.Column('Group_ID', sa.INTEGER, primary_key = True, autoincrement = False),
        sa.Column('Team_ID', sa.VARCHAR(4), sa.ForeignKey(teams_mt.c.Team_ID)),
        sa.Column('Tournament_ID', sa.CHAR(6), sa.ForeignKey(tournaments_mt.c.Tournament_ID)),
        sa.Column('Tournament', sa.VARCHAR(30), nullable = False),
        sa.Column('Group', sa.VARCHAR(5), nullable = False),
        sa.Column('GSRound', sa.CHAR(1), nullable = False),
        sa.Column('Pos', sa.INTEGER, nullable = False),
        sa.Column('Team', sa.VARCHAR(30), nullable = False),
        sa.Column('Pld', sa.INTEGER, nullable = False),
        sa.Column('W', sa.INTEGER, nullable = False),
        sa.Column('D', sa.INTEGER, nullable = False),
        sa.Column('L', sa.INTEGER, nullable = False),
        sa.Column('GF', sa.INTEGER, nullable = False),
        sa.Column('GA', sa.INTEGER, nullable = False),
        sa.Column('GD', sa.INTEGER, nullable = False),
        sa.Column('Pts', sa.INTEGER, nullable = False),
        sa.Column('Result', sa.VARCHAR(50), nullable = False),
        sa.Column('GR', sa.VARCHAR(10), nullable = True))
    print('Groups table created...')

    metadata_obj.create_all(engine)

    # Load master tournaments data to SQL Server
    tournament_df.to_sql('Tournaments_Master', engine, if_exists = 'append', index = False)
    print('Tournaments_Master data processed...')

    # Load master teams data to SQL Server
    teams_df.to_sql('Teams_Master', engine, schema = 'dbo', if_exists = 'append', index = False)
    print('Teams_Master data processed...')

    # Load master players data to SQL Server
    players_df.to_sql('Players_Master', engine, schema = 'dbo', if_exists = 'append', index = False)
    print('Players_Master data processed...')

    # Load rosters data to SQL Server
    rosters_ds.to_sql('Rosters', engine, schema = 'dbo', if_exists = 'append', index = False)
    print('Rosters data processed...')

    # Load matches data to SQl server
    matches_ds.to_sql('Matches', engine, schema = 'dbo', if_exists = 'append', index = False)
    print('Matches data processed...')

    # Load groups data to SQL sever.
    groups_ds.to_sql('Groups', engine, schema = 'dbo', if_exists = 'append', index = False)
    print('Groups data processed...')

main()
