% Entities: Superheroes & Superwomen
superhero(iron_man).
superhero(captain_america).
superhero(batman).

superwoman(black_widow).
superwoman(wonder_woman).

% General character predicate (analogous to student)
character(Hero) :- superhero(Hero).
character(Hero) :- superwoman(Hero).

% Movies (analogous to courses)
movie(avengers_assemble).
movie(civil_war).
movie(worlds_collide).
movie(justice_league).
movie(multiverse_crisis).

% Appearances (analogous to enroll)
appears_in(iron_man, avengers_assemble).
appears_in(iron_man, multiverse_crisis).
appears_in(captain_america, avengers_assemble).
appears_in(captain_america, civil_war).
appears_in(black_widow, worlds_collide).
appears_in(black_widow, civil_war).
appears_in(batman, multiverse_crisis).
appears_in(batman, justice_league).
appears_in(wonder_woman, worlds_collide).
appears_in(wonder_woman, justice_league).

% Performance Ratings out of 100 (analogous to grades)
rating(iron_man, avengers_assemble, 90).
rating(iron_man, multiverse_crisis, 85).
rating(captain_america, avengers_assemble, 78).
rating(captain_america, civil_war, 92).
rating(black_widow, worlds_collide, 88).
rating(black_widow, civil_war, 95).
rating(batman, multiverse_crisis, 80).
rating(batman, justice_league, 85).
rating(wonder_woman, worlds_collide, 92).
rating(wonder_woman, justice_league, 98).

% Rule 1: Characters appearing in both Avengers Assemble and Multiverse Crisis
% (Analogous to math_physics_students)
avengers_multiverse_heroes(Hero) :- 
    appears_in(Hero, avengers_assemble), 
    appears_in(Hero, multiverse_crisis).

% Rule 2: Characters appearing in crisis/conflict storyline movies 
% (Analogous to science_students)
crisis_movies_heroes(Hero) :- 
    appears_in(Hero, Movie), 
    member(Movie, [worlds_collide, civil_war, multiverse_crisis]).

% Rule 3: Calculate the average rating of a character across all their movies
% (Analogous to average_grade)
average_rating(Hero, Average) :- 
    character(Hero), 
    findall(Score, rating(Hero, _, Score), Scores), 
    sum_list(Scores, Sum), 
    length(Scores, Count), 
    Average is Sum / Count.

% Rule 4: Find the highest-rated character based on their average score
% (Analogous to top_student)
top_hero(Hero) :- 
    average_rating(Hero, Avg1), 
    \+ (average_rating(Hero2, Avg2), Avg2 > Avg1).

% Rule 5: Identify heroes with a rating above 90 in any movie
high_performers(Hero) :- 
    rating(Hero, _, Score), 
    Score > 90.

% Rule 6: Find characters who are either superheroes OR superwomen
any_super_character(Hero) :- 
    superhero(Hero). 
any_super_character(Hero) :- 
    superwoman(Hero).