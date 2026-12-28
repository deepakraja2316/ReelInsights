# Reel Insights — SQL Query Execution Summary

Database: `reel_insights.db` | Total queries executed: **25**

## QUERY 01: Dataset Overview KPIs

| total_movies | earliest_year | latest_year | avg_rating | avg_runtime_min | movies_with_budget | movies_with_revenue | movies_with_both_financials |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4803 | 1916 | 2017 | 6.09 | 107.7 | 3766 | 3376 | 3229 |

## QUERY 02: Top 15 Highest-Rated Movies (Minimum 500 Votes)

| title | release_year | vote_average | vote_count | popularity | original_language |
| --- | --- | --- | --- | --- | --- |
| The Shawshank Redemption | 1994 | 8.5 | 8205 | 136.75 | en |
| The Godfather | 1972 | 8.4 | 5893 | 143.66 | en |
| Fight Club | 1999 | 8.3 | 9413 | 146.76 | en |
| Pulp Fiction | 1994 | 8.3 | 8428 | 121.46 | en |
| Schindler's List | 1993 | 8.3 | 4329 | 104.47 | en |
| Whiplash | 2014 | 8.3 | 4254 | 192.53 | en |
| Spirited Away | 2001 | 8.3 | 3840 | 118.97 | ja |
| The Godfather: Part II | 1974 | 8.3 | 3338 | 105.79 | en |
| The Dark Knight | 2008 | 8.2 | 12002 | 187.32 | en |
| Forrest Gump | 1994 | 8.2 | 7927 | 138.13 | en |

_Showing top 10 of 15 rows._

## QUERY 03: Top 15 Most Popular Movies

| title | release_year | popularity | vote_average | vote_count | revenue_musd |
| --- | --- | --- | --- | --- | --- |
| Minions | 2015 | 875.58 | 6.4 | 4571 | 1156.73 |
| Interstellar | 2014 | 724.25 | 8.1 | 10867 | 675.12 |
| Deadpool | 2016 | 514.57 | 7.4 | 10995 | 783.11 |
| Guardians of the Galaxy | 2014 | 481.1 | 7.9 | 9742 | 773.33 |
| Mad Max: Fury Road | 2015 | 434.28 | 7.2 | 9427 | 378.86 |
| Jurassic World | 2015 | 418.71 | 6.5 | 8662 | 1513.53 |
| Pirates of the Caribbean: The Curse of the Black Pearl | 2003 | 271.97 | 7.5 | 6985 | 655.01 |
| Dawn of the Planet of the Apes | 2014 | 243.79 | 7.3 | 4410 | 710.64 |
| The Hunger Games: Mockingjay - Part 1 | 2014 | 206.23 | 6.6 | 5584 | 752.1 |
| Big Hero 6 | 2014 | 203.73 | 7.8 | 6135 | 652.11 |

_Showing top 10 of 15 rows._

## QUERY 04: Top 15 Highest-Grossing Movies

| title | release_year | budget_musd | revenue_musd | profit_musd | roi_pct |
| --- | --- | --- | --- | --- | --- |
| Avatar | 2009 | 237.0 | 2787.97 | 2550.97 | 1076.4 |
| Titanic | 1997 | 200.0 | 1845.03 | 1645.03 | 822.5 |
| The Avengers | 2012 | 220.0 | 1519.56 | 1299.56 | 590.7 |
| Jurassic World | 2015 | 150.0 | 1513.53 | 1363.53 | 909.0 |
| Furious 7 | 2015 | 190.0 | 1506.25 | 1316.25 | 692.8 |
| Avengers: Age of Ultron | 2015 | 280.0 | 1405.4 | 1125.4 | 401.9 |
| Frozen | 2013 | 150.0 | 1274.22 | 1124.22 | 749.5 |
| Iron Man 3 | 2013 | 200.0 | 1215.44 | 1015.44 | 507.7 |
| Minions | 2015 | 74.0 | 1156.73 | 1082.73 | 1463.2 |
| Captain America: Civil War | 2016 | 250.0 | 1153.3 | 903.3 | 361.3 |

_Showing top 10 of 15 rows._

## QUERY 05: Top 15 Most Profitable Movies (Net Profit)

| title | release_year | budget_musd | revenue_musd | profit_musd | roi_pct |
| --- | --- | --- | --- | --- | --- |
| Avatar | 2009 | 237.0 | 2787.97 | 2550.97 | 1076.4 |
| Titanic | 1997 | 200.0 | 1845.03 | 1645.03 | 822.5 |
| Jurassic World | 2015 | 150.0 | 1513.53 | 1363.53 | 909.0 |
| Furious 7 | 2015 | 190.0 | 1506.25 | 1316.25 | 692.8 |
| The Avengers | 2012 | 220.0 | 1519.56 | 1299.56 | 590.7 |
| Avengers: Age of Ultron | 2015 | 280.0 | 1405.4 | 1125.4 | 401.9 |
| Frozen | 2013 | 150.0 | 1274.22 | 1124.22 | 749.5 |
| Minions | 2015 | 74.0 | 1156.73 | 1082.73 | 1463.2 |
| The Lord of the Rings: The Return of the King | 2003 | 94.0 | 1118.89 | 1024.89 | 1090.3 |
| Iron Man 3 | 2013 | 200.0 | 1215.44 | 1015.44 | 507.7 |

_Showing top 10 of 15 rows._

## QUERY 06: Top 15 Highest ROI Movies (Budget >= $5M)

| title | release_year | budget_musd | revenue_musd | roi_pct |
| --- | --- | --- | --- | --- |
| E.T. the Extra-Terrestrial | 1982 | 10.5 | 792.91 | 7451.5 |
| My Big Fat Greek Wedding | 2002 | 5.0 | 368.74 | 7274.9 |
| Star Wars | 1977 | 11.0 | 775.4 | 6949.1 |
| Jaws | 1975 | 7.0 | 470.65 | 6623.6 |
| Crocodile Dundee | 1986 | 5.0 | 328.2 | 6464.1 |
| The Exorcist | 1973 | 8.0 | 441.31 | 5416.3 |
| Four Weddings and a Funeral | 1994 | 6.0 | 254.7 | 4145.0 |
| Paranormal Activity 3 | 2011 | 5.0 | 205.7 | 4014.1 |
| The Godfather | 1972 | 6.0 | 245.07 | 3984.4 |
| Annabelle | 2014 | 6.5 | 255.27 | 3827.3 |

_Showing top 10 of 15 rows._

## QUERY 07: Biggest Box Office Losses (Negative Profit)

| title | release_year | budget_musd | revenue_musd | loss_musd |
| --- | --- | --- | --- | --- |
| The Lone Ranger | 2013 | 255.0 | 89.29 | -165.71 |
| The Alamo | 2004 | 145.0 | 25.82 | -119.18 |
| Mars Needs Moms | 2011 | 150.0 | 38.99 | -111.01 |
| The 13th Warrior | 1999 | 160.0 | 61.7 | -98.3 |
| The Adventures of Pluto Nash | 2002 | 100.0 | 7.1 | -92.9 |
| Metropolis | 1927 | 92.62 | 0.65 | -91.97 |
| Cutthroat Island | 1995 | 98.0 | 10.02 | -87.98 |
| Flushed Away | 2006 | 149.0 | 64.46 | -84.54 |
| Australia | 2008 | 130.0 | 49.55 | -80.45 |
| Town & Country | 2001 | 90.0 | 10.37 | -79.63 |

_Showing top 10 of 15 rows._

## QUERY 08: Movie Releases and Revenue by Year (2000 Onwards)

| release_year | movie_count | avg_rating | avg_runtime_min | avg_revenue_musd | total_revenue_musd |
| --- | --- | --- | --- | --- | --- |
| 2017 | 1 | 7.4 | 102.0 | NULL | NULL |
| 2016 | 104 | 5.83 | 108.7 | 198.1 | 14461.16 |
| 2015 | 216 | 5.59 | 105.6 | 180.75 | 22775.02 |
| 2014 | 238 | 5.58 | 105.2 | 168.67 | 24120.49 |
| 2013 | 231 | 6.09 | 106.7 | 143.63 | 23411.49 |
| 2012 | 208 | 5.91 | 104.7 | 160.94 | 24141.71 |
| 2011 | 223 | 6.01 | 104.2 | 115.26 | 20516.92 |
| 2010 | 225 | 5.97 | 106.5 | 119.0 | 20348.57 |
| 2009 | 247 | 6.07 | 104.8 | 130.89 | 21072.65 |
| 2008 | 227 | 6.1 | 104.7 | 115.58 | 18146.48 |

_Showing top 10 of 18 rows._

## QUERY 09: Genre Distribution and Average Performance (Multi-Table JOIN)

| genre_name | movie_count | avg_rating | avg_popularity | avg_runtime_min | avg_budget_musd | avg_revenue_musd | total_revenue_busd |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Drama | 2297 | 6.39 | 17.76 | 113.7 | 27.41 | 78.4 | 119.71 |
| Comedy | 1722 | 5.95 | 18.22 | 100.4 | 33.25 | 104.57 | 122.76 |
| Thriller | 1274 | 6.01 | 24.46 | 107.8 | 37.96 | 107.66 | 103.25 |
| Action | 1154 | 5.99 | 30.94 | 110.6 | 58.56 | 173.36 | 162.96 |
| Romance | 894 | 6.21 | 15.96 | 109.6 | 26.7 | 88.81 | 53.64 |
| Adventure | 790 | 6.16 | 39.27 | 111.5 | 72.88 | 244.21 | 164.84 |
| Crime | 696 | 6.27 | 22.85 | 110.1 | 32.58 | 85.74 | 46.04 |
| Science Fiction | 535 | 6.01 | 36.45 | 107.5 | 58.42 | 185.8 | 81.56 |
| Horror | 519 | 5.63 | 18.3 | 97.5 | 18.58 | 65.7 | 22.6 |
| Family | 513 | 6.03 | 27.83 | 97.7 | 63.46 | 218.02 | 83.28 |

_Showing top 10 of 20 rows._

## QUERY 10: Highest-Rated Genres (Minimum 50 Movies, Vote Count >= 100)

| genre_name | qualified_movies | avg_rating | avg_roi_pct_1m_plus |
| --- | --- | --- | --- |
| War | 95 | 6.93 | 403.1 |
| History | 120 | 6.88 | 249.8 |
| Drama | 1373 | 6.69 | 314.8 |
| Music | 94 | 6.57 | 429.4 |
| Animation | 189 | 6.53 | 380.8 |
| Crime | 532 | 6.46 | 245.5 |
| Romance | 533 | 6.44 | 390.7 |
| Mystery | 277 | 6.38 | 265.7 |
| Adventure | 657 | 6.27 | 310.7 |
| Family | 371 | 6.25 | 369.6 |

_Showing top 10 of 16 rows._

## QUERY 11: Top 20 Most Frequent Actors (All Credits)

| actor_name | movie_count | avg_rating | total_box_office_busd |
| --- | --- | --- | --- |
| Samuel L. Jackson | 67 | 6.44 | 14.81 |
| Robert De Niro | 57 | 6.45 | 4.88 |
| Bruce Willis | 51 | 6.25 | 7.35 |
| Matt Damon | 48 | 6.63 | 7.59 |
| Morgan Freeman | 46 | 6.58 | 9.28 |
| Steve Buscemi | 43 | 6.25 | 5.69 |
| Liam Neeson | 41 | 6.36 | 8.76 |
| Johnny Depp | 40 | 6.41 | 8.64 |
| Owen Wilson | 40 | 5.99 | 6.33 |
| John Goodman | 39 | 6.27 | 5.87 |

_Showing top 10 of 20 rows._

## QUERY 12: Top 15 Lead Actors (cast_order = 0, Minimum 5 Movies)

| actor_name | lead_roles | avg_rating | avg_revenue_musd | total_lead_revenue_busd |
| --- | --- | --- | --- | --- |
| Tom Cruise | 23 | 6.58 | 329.15 | 7.57 |
| Tom Hanks | 24 | 7.02 | 318.72 | 7.33 |
| Robert Downey Jr. | 12 | 6.73 | 588.14 | 6.47 |
| Johnny Depp | 27 | 6.6 | 243.07 | 6.32 |
| Will Smith | 15 | 6.53 | 380.36 | 5.71 |
| Daniel Radcliffe | 7 | 7.29 | 791.26 | 5.54 |
| Ben Stiller | 22 | 5.97 | 249.16 | 5.23 |
| Bruce Willis | 30 | 6.2 | 180.56 | 4.88 |
| Leonardo DiCaprio | 16 | 7.12 | 271.29 | 4.07 |
| Christian Bale | 16 | 6.86 | 244.78 | 3.92 |

_Showing top 10 of 15 rows._

## QUERY 13: Top 20 Directors by Total Box Office Revenue

| director_name | movie_count | avg_rating | avg_revenue_musd | total_revenue_busd |
| --- | --- | --- | --- | --- |
| Steven Spielberg | 27 | 6.97 | 338.79 | 9.15 |
| Peter Jackson | 9 | 7.33 | 722.07 | 6.5 |
| James Cameron | 7 | 7.33 | 840.51 | 5.88 |
| Michael Bay | 12 | 6.4 | 486.04 | 5.83 |
| Christopher Nolan | 8 | 7.8 | 528.44 | 4.23 |
| Chris Columbus | 11 | 6.59 | 413.96 | 3.73 |
| Robert Zemeckis | 13 | 6.92 | 276.2 | 3.59 |
| George Lucas | 5 | 6.96 | 667.82 | 3.34 |
| Tim Burton | 14 | 6.73 | 238.39 | 3.34 |
| Ridley Scott | 16 | 6.69 | 199.35 | 3.19 |

_Showing top 10 of 20 rows._

## QUERY 14: Top 15 Directors by Average Rating (Minimum 5 Directed Movies)

| director_name | movie_count | avg_rating | avg_popularity | total_revenue_busd |
| --- | --- | --- | --- | --- |
| Christopher Nolan | 8 | 7.8 | 185.37 | 4.23 |
| Stanley Kubrick | 6 | 7.68 | 48.05 | 0.31 |
| Quentin Tarantino | 10 | 7.55 | 62.23 | 1.53 |
| David Lynch | 5 | 7.44 | 24.69 | 0.08 |
| Wes Anderson | 7 | 7.41 | 33.73 | 0.41 |
| Martin Scorsese | 16 | 7.37 | 41.5 | 1.95 |
| David Fincher | 10 | 7.34 | 76.04 | 2.14 |
| Peter Jackson | 9 | 7.33 | 88.0 | 6.5 |
| James Cameron | 7 | 7.33 | 79.68 | 5.88 |
| Francis Ford Coppola | 9 | 7.32 | 51.38 | 0.86 |

_Showing top 10 of 15 rows._

## QUERY 15: Crew Department Distribution

| department | total_credits | unique_crew_members | movies_covered |
| --- | --- | --- | --- |
| Production | 27675 | 11349 | 3924 |
| Sound | 16176 | 5062 | 3643 |
| Art | 14853 | 6486 | 2996 |
| Crew | 13826 | 8748 | 1992 |
| Costume & Make-Up | 11188 | 4951 | 2608 |
| Writing | 10688 | 5871 | 4580 |
| Camera | 9204 | 3609 | 3552 |
| Directing | 8149 | 4077 | 4773 |
| Editing | 7855 | 3011 | 3584 |
| Visual Effects | 7553 | 4326 | 1281 |

_Showing top 10 of 12 rows._

## QUERY 16: Original Language Distribution (Top 15)

| original_language | movie_count | pct_of_total | avg_rating | total_revenue_busd |
| --- | --- | --- | --- | --- |
| en | 4505 | 93.8 | 6.07 | 389.59 |
| fr | 70 | 1.46 | 6.43 | 0.87 |
| es | 32 | 0.67 | 6.66 | 0.6 |
| de | 27 | 0.56 | 6.33 | 0.38 |
| zh | 27 | 0.56 | 6.3 | 1.13 |
| hi | 19 | 0.4 | 6.01 | 0.14 |
| ja | 16 | 0.33 | 7.05 | 1.06 |
| it | 14 | 0.29 | 7.03 | 0.04 |
| cn | 12 | 0.25 | 6.5 | 0.4 |
| ko | 11 | 0.23 | 6.67 | 0.28 |

_Showing top 10 of 15 rows._

## QUERY 17: Runtime Bucket Analysis

| runtime_category | movie_count | avg_rating | avg_popularity | avg_revenue_musd |
| --- | --- | --- | --- | --- |
| Epic (150+ min) | 179 | 7.03 | 42.7 | 258.74 |
| Feature (120-149 min) | 894 | 6.64 | 32.05 | 170.91 |
| Standard (90-119 min) | 3023 | 6.03 | 19.34 | 94.57 |
| Short (< 90 min) | 670 | 5.53 | 12.61 | 74.81 |

## QUERY 18: Top 20 Most Common Movie Keywords

| keyword_name | movie_count | avg_rating | avg_revenue_musd |
| --- | --- | --- | --- |
| woman director | 324 | 6.0 | 87.25 |
| independent film | 318 | 6.25 | 10.33 |
| duringcreditsstinger | 307 | 6.1 | 208.01 |
| based on novel | 197 | 6.6 | 158.27 |
| murder | 189 | 6.23 | 67.65 |
| aftercreditsstinger | 170 | 6.22 | 248.26 |
| violence | 150 | 6.28 | 120.22 |
| dystopia | 139 | 6.37 | 167.37 |
| sport | 126 | 6.24 | 65.01 |
| revenge | 118 | 6.15 | 137.24 |

_Showing top 10 of 20 rows._

## QUERY 19: Movies Above Average Budget AND Above Average Revenue (Subqueries)

| title | release_year | budget_musd | revenue_musd | vote_average |
| --- | --- | --- | --- | --- |
| Avatar | 2009 | 237.0 | 2787.97 | 7.2 |
| Titanic | 1997 | 200.0 | 1845.03 | 7.5 |
| The Avengers | 2012 | 220.0 | 1519.56 | 7.4 |
| Jurassic World | 2015 | 150.0 | 1513.53 | 6.5 |
| Furious 7 | 2015 | 190.0 | 1506.25 | 7.3 |
| Avengers: Age of Ultron | 2015 | 280.0 | 1405.4 | 7.3 |
| Frozen | 2013 | 150.0 | 1274.22 | 7.3 |
| Iron Man 3 | 2013 | 200.0 | 1215.44 | 6.8 |
| Minions | 2015 | 74.0 | 1156.73 | 6.4 |
| Captain America: Civil War | 2016 | 250.0 | 1153.3 | 7.1 |

_Showing top 10 of 15 rows._

## QUERY 20: Decade-by-Decade Industry Evolution (CTE)

| decade_label | movie_count | avg_runtime_min | avg_rating | avg_budget_musd | avg_revenue_musd | total_revenue_busd |
| --- | --- | --- | --- | --- | --- | --- |
| 1950s | 27 | 120.5 | 7.09 | 2.88 | 15.36 | 0.38 |
| 1960s | 71 | 130.2 | 6.94 | 5.62 | 37.77 | 2.23 |
| 1970s | 109 | 116.3 | 6.77 | 8.58 | 77.9 | 6.54 |
| 1980s | 278 | 110.6 | 6.37 | 15.55 | 80.78 | 16.96 |
| 1990s | 778 | 110.7 | 6.24 | 35.86 | 109.66 | 61.3 |
| 2000s | 2048 | 105.9 | 6.07 | 40.16 | 112.1 | 156.6 |
| 2010s | 1446 | 105.7 | 5.86 | 43.64 | 149.18 | 149.78 |

## QUERY 21: Top-Grossing Movie per Genre (CTE + ROW_NUMBER Window Function)

| genre_name | top_grossing_movie | release_year | revenue_musd |
| --- | --- | --- | --- |
| Adventure | Avatar | 2009 | 2787.97 |
| Fantasy | Avatar | 2009 | 2787.97 |
| Action | Avatar | 2009 | 2787.97 |
| Science Fiction | Avatar | 2009 | 2787.97 |
| Drama | Titanic | 1997 | 1845.03 |
| Thriller | Titanic | 1997 | 1845.03 |
| Romance | Titanic | 1997 | 1845.03 |
| Animation | Frozen | 2013 | 1274.22 |
| Family | Frozen | 2013 | 1274.22 |
| Comedy | Minions | 2015 | 1156.73 |

_Showing top 10 of 19 rows._

## QUERY 22: Top-Rated Movie per Decade (Minimum 250 Votes, RANK Window Function)

| decade_label | title | release_year | vote_average | vote_count |
| --- | --- | --- | --- | --- |
| 1960s | Psycho | 1960 | 8.2 | 2320 |
| 1970s | The Godfather | 1972 | 8.4 | 5893 |
| 1980s | The Empire Strikes Back | 1980 | 8.2 | 5879 |
| 1990s | The Shawshank Redemption | 1994 | 8.5 | 8205 |
| 2000s | Spirited Away | 2001 | 8.3 | 3840 |
| 2010s | Whiplash | 2014 | 8.3 | 4254 |

## QUERY 23: Year-over-Year Box Office Revenue Growth (CTE + LAG Window Function)

| release_year | movie_count | total_revenue_busd | prev_year_busd | yoy_growth_pct |
| --- | --- | --- | --- | --- |
| 2000 | 109 | 10.95 | NULL | NULL |
| 2001 | 125 | 13.27 | 10.95 | 21.2 |
| 2002 | 135 | 14.61 | 13.27 | 10.1 |
| 2003 | 113 | 14.21 | 14.61 | -2.7 |
| 2004 | 143 | 16.28 | 14.21 | 14.5 |
| 2005 | 151 | 14.93 | 16.28 | -8.3 |
| 2006 | 170 | 16.64 | 14.93 | 11.4 |
| 2007 | 133 | 16.49 | 16.64 | -0.9 |
| 2008 | 157 | 18.15 | 16.49 | 10.0 |
| 2009 | 161 | 21.07 | 18.15 | 16.1 |

_Showing top 10 of 17 rows._

## QUERY 24: Most Frequent Director-Actor Collaborations (Self-Table JOIN via Movies)

| director_name | actor_name | collaborations | avg_rating | total_revenue_musd |
| --- | --- | --- | --- | --- |
| Woody Allen | Woody Allen | 14 | 6.61 | 202.0 |
| Clint Eastwood | Clint Eastwood | 10 | 6.92 | 1160.8 |
| Tyler Perry | Tyler Perry | 8 | 6.21 | 263.0 |
| Dennis Dugan | Adam Sandler | 7 | 5.76 | 1360.6 |
| Martin Scorsese | Robert De Niro | 7 | 7.43 | 399.5 |
| Peter Jackson | Ian McKellen | 6 | 7.63 | 5852.1 |
| Tim Burton | Johnny Depp | 6 | 6.8 | 1922.1 |
| Robert Rodriguez | Antonio Banderas | 6 | 5.83 | 592.6 |
| Michael Moore | Michael Moore | 6 | 6.95 | 203.4 |
| Kevin Smith | Jason Mewes | 6 | 6.72 | 148.6 |

_Showing top 10 of 15 rows._

## QUERY 25: Genre Profit Share and Running Cumulative Revenue (Window SUM)

| genre_name | profitable_sample_size | total_profit_busd | share_of_genre_mentions_pct |
| --- | --- | --- | --- |
| Adventure | 661 | 112.84 | 14.83 |
| Action | 918 | 105.04 | 13.8 |
| Comedy | 1110 | 80.28 | 10.55 |
| Drama | 1441 | 74.85 | 9.84 |
| Thriller | 935 | 64.73 | 8.51 |
| Family | 365 | 57.52 | 7.56 |
| Fantasy | 342 | 55.64 | 7.31 |
| Science Fiction | 431 | 54.29 | 7.13 |
| Animation | 188 | 37.24 | 4.89 |
| Romance | 574 | 36.89 | 4.85 |

_Showing top 10 of 19 rows._
