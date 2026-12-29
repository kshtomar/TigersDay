# Covers the page in /public, the game rules are in README.md
# Unless a scenario says otherwise, setup is closed and no war title is showing

Feature: Play Tiger's Day in the browser

  Rule: Setup comes before the first war

    Scenario: Open the page
      When I open the page
      Then I see the setup dialog with the play options
      And I see AlphaTiger's version, release date and estimated Elo
      And the options are the bot as opponent, British as my side, hints on and a bot of about 1,875 Elo

    Scenario: Begin
      Given the setup dialog is open
      When I click "Begin"
      Then the title "First War" with "1767–1769" shows for 3 seconds
      And the play options move to the settings menu

    Scenario: Escape does not skip setup
      Given the setup dialog is open
      When I press Escape
      Then the setup dialog is still open

  Rule: The tutorial teaches the game without touching it

    Scenario: Step through the lessons
      When I open the tutorial
      Then I see lesson "1 / 6" and cannot go back
      When I click "Next" 5 times
      Then I see lesson "6 / 6" and "Next" reads "Done"

    Scenario Outline: Leave the tutorial
      Given I opened the tutorial from <origin>
      When I <leave>
      Then I am back at <origin>

      Examples:
        | origin           | leave                           |
        | the setup dialog | click "Skip"                    |
        | the setup dialog | press Escape                    |
        | the game         | click "Done" on the last lesson |

    Scenario: Watch a demo
      Given a lesson with a demo is open
      When I choose an example
      Then it plays step by step with a pointer and captions
      And I can pause it or replay it from the start
      And my game does not change

    Scenario: The bot waits for the tutorial
      Given it is the bot's turn and it has not started thinking
      When I open the tutorial
      Then the bot does not move until I leave the tutorial

  Rule: Choosing how to play starts a new game

    Scenario Outline: Choose a mode
      When I choose "<mode>"
      Then a new game starts
      And <british> plays British and <mysore> plays Mysore
      And the side choice is <side choice>

      Examples:
        | mode                         | british | mysore  | side choice |
        | Play against the bot         | I       | the bot | shown       |
        | Play a friend on this device | I       | I       | hidden      |
        | Watch the bot play itself    | the bot | the bot | hidden      |

    Scenario: Choose Mysore against the bot
      Given I play against the bot
      When I choose to play as Mysore
      Then a new game starts and the bot makes the first move

    Scenario Outline: Set the bot's strength
      When I drag the strength slider to <elo>
      Then the label reads "About <elo> Elo" and "<network> · <sims> sims a move"
      And the bot plays with that network and sims from its next move
      And hints still come from the deployed network at 10,000 sims

      Examples:
        | elo   | network | sims  |
        | 800   | v8      | 35    |
        | 1,000 | v8      | 566   |
        | 1,300 | v11     | 1,600 |
        | 1,400 | v13     | 400   |
        | 1,425 | v13     | 566   |
        | 1,875 | v23     | 400   |
        | 2,000 | v23     | 2,263 |

    Scenario: A new game stops the old search
      Given the bot is thinking
      When I start a game against a friend on this device
      Then the turn track stops pulsing

  Rule: I move an army by clicking the map

    Background:
      Given a new game where I play British

    Scenario: Select an army
      When I click the Fresh army in Bombay
      Then Bombay is selected
      And only Goa, Satara and Poona glow
      And I see the "Rest" button

    Scenario: Move
      Given I selected the army in Bombay
      When I click Goa
      Then a Tired army is in Goa and Bombay is empty
      And the turn track reads "Mysore to play a card"

    Scenario: Rest
      Given I selected the army in Bombay
      When I click "Rest"
      Then the army in Bombay is Tired

    Scenario Outline: Cancel a selection
      Given I selected the army in Bombay
      When I <cancel>
      Then nothing is selected and nothing glows

      Examples:
        | cancel             |
        | click Bombay again |
        | press Escape       |

    Scenario: Change selection
      Given I selected the army in Bombay
      When I click the Fresh army in Madras
      Then Madras is selected instead

    Scenario: Attack a fort
      Given I selected a Fresh army next to a fort
      When I click the fort
      Then the army stays and becomes Tired
      And a battle marker between them shows the net Strength in the color of the side ahead
      And the turn track highlights "Resolve battle"

  Rule: I play a card by clicking it

    Background:
      Given it is my turn to play a card

    Scenario Outline: Play card text
      Given <card> has a legal target
      When I click the body of <card>
      Then its legal targets glow and "Pass" is hidden
      When I click <targets>
      Then the card is used and the board changes

      Examples: One click
        | card            | targets        |
        | Sepoy Mutiny    | an army        |
        | French Alliance | an empty space |
        | Monsoon         | a Fresh army   |
        | Highlanders     | an empty coast |
        | Princely States | an empty key   |

      Examples: Two clicks
        | card            | targets                              |
        | Sea Trade       | a coastal fort, then a space         |
        | Royal Navy      | an army, then a coast                |
        | Divide and Rule | a fort, then an adjacent space       |
        | Force March     | a Tired army, then an adjacent space |

    Scenario: Play a card without a target
      When I click the body of Cavalry Raid
      Then it plays at once and British lose a random card if they have one

    Scenario: Add Strength
      Given a battle is unresolved
      When I click the number on an available card
      Then the card is used and its number counts in the battle

    Scenario: The number does nothing outside a battle
      Given there is no battle
      When I click the number on an available card
      Then nothing changes

    Scenario: Draw a used card
      Given I play Mysore, Iron Rockets is available and Monsoon is used
      When I click Iron Rockets
      Then Monsoon is highlighted
      When I click Monsoon
      Then Monsoon is available and Iron Rockets is used

    Scenario Outline: Put a card back
      Given I selected a card
      When I <cancel>
      Then no card is selected and no card is used

      Examples:
        | cancel               |
        | click the card again |
        | press Escape         |

    Scenario: Pass
      Given no card is selected
      When I click "Pass"
      Then no card is used and the next step begins

  Rule: I can only act on my turn

    Scenario Outline: Clicks are ignored
      Given <situation>
      When I click an army, a card or "Pass"
      Then nothing changes

      Examples:
        | situation                     |
        | the bot is to move            |
        | my online opponent is to move |
        | a war title is showing        |

    Scenario: The bot replies
      Given I play against the bot
      When my move hands the turn to the bot
      Then the turn track pulses while the bot thinks
      And the page still responds
      And the bot plays a legal move

  Rule: The turn track follows the game

    Scenario Outline: A war begins
      When war <turn> begins
      Then the title "<name>" with "<dates>" shows for 3 seconds
      And the turn track marks war <turn> as current and earlier wars as done

      Examples:
        | turn | name       | dates     |
        | 1    | First War  | 1767–1769 |
        | 2    | Second War | 1780–1784 |
        | 3    | Third War  | 1790–1792 |
        | 4    | Fourth War | 1798–1799 |

    Scenario Outline: The game ends
      When <event>
      Then the title "<title>" shows with "<reason>"
      And the turn track shows the winner in place of the steps and buttons

      Examples:
        | event                         | title           | reason             |
        | British hold all 5 keys       | British Victory | ARMY IN ALL 5 KEYS |
        | the fourth war ends otherwise | Mysore Victory  | 4TH WAR ENDED      |

    Scenario: The last battle leaves the map
      Given British win a battle for the fifth key
      When the game ends
      Then there is no battle marker

  Rule: A side can resign

    Scenario: Resign
      Given I play British against the bot
      When I click "Resign" and confirm
      Then the title "Mysore Victory" shows with "BRITISH RESIGNED"

    Scenario: Change my mind
      When I click "Resign" and cancel
      Then the game goes on

    Scenario Outline: A resigned game stays over
      Given <situation>
      When I resign and then <event>
      Then the turn track still shows the winner

      Examples:
        | situation           | event                             |
        | the bot is thinking | its search finishes               |
        | hints are on        | I move the cursor over a bot line |

    Scenario: The side to move resigns on a shared device
      Given two friends play on this device and Mysore is to move
      When they click "Resign" and confirm
      Then British win

  Rule: Hints show what the bot thinks

    Background:
      Given "Show who is ahead" is on

    Scenario: Follow the evaluation
      When the position changes
      Then the bar moves as the search deepens, positive for British and negative for Mysore
      And I see up to 3 lines of up to 6 moves, each with its score and visits
      And a line stops at a random discard, shown as a die in the color of the side discarding

    Scenario: Preview a line
      When I hover over a move in a line
      Then the map, cards and turn track show the position after that move
      When the cursor leaves the lines
      Then they show the live game again

    Scenario: Copy a position from a line
      When I click a move in a line
      Then the position after it is on my clipboard
      And the move reads "copied" for 1 second

    Scenario: Forecast the board
      When I click a step number in the forecast bar
      Then each space shows a pie of how often it holds a Fresh army, Tired army, fort or nothing
      When I click "Now"
      Then the pies are gone

    Scenario: Filter the forecast
      Given the forecast shows a step
      When I click a slice of a pie
      Then the space is locked and every step counts only futures where it holds that piece
      When I click the slice again
      Then the filter is gone

    Scenario: Turn hints off
      When I turn off "Show who is ahead"
      Then the bar, lines and forecast are hidden

  Rule: Friends play online with a room code

    Scenario: Host a room
      Given I chose "Play a friend online"
      When I click "Host room"
      Then I see a code of "TIGER-" and 4 characters that I can copy
      And the status is "hosting"

    Scenario: Join a room
      Given a friend hosts a room as British
      When I enter its code in any case and click "Join"
      Then both of us see the status "connected" and settings close
      And I play Mysore

    Scenario Outline: Stay in sync
      Given I am connected to a friend
      When I <action>
      Then my friend sees <result>

      Examples:
        | action          | result                                   |
        | make a move     | the same board, random discards included |
        | reset the board | a new game                               |
        | resign          | that they won                            |

    Scenario: The guest leaves
      Given I host a room and a guest is connected
      When the guest disconnects
      Then the status is "hosting" and the code still works

    Scenario: Leave online play
      Given I am connected to a friend
      When I choose another mode
      Then the status is "offline" and a new game starts

    Scenario: Join a game in progress
      Given the host moved before the guest joined
      When the guest joins
      Then the guest sees the host's board

    Scenario Outline: Changes in settings reach my friend
      Given I am connected to a friend
      When I <change>
      Then we still see the same board and play opposite sides

      Examples:
        | change                |
        | load a game state     |
        | choose the other side |

  Rule: Settings can save, load and inspect a game

    Scenario: Copy and load a game
      Given I clicked "Copy game state"
      When I paste it into "Game state" and click "Load"
      Then the board, cards, turn and battle are as they were
      And no war title shows
      And the settings menu closes

    Scenario: Load nothing
      Given "Game state" is empty
      When I click "Load"
      Then nothing changes

    Scenario: Reset the board
      When I click "Reset board"
      Then a new game starts in the same mode

    Scenario: Show the move log
      When I turn on "Show move log"
      Then I see every legal move and their count
      And clicking a move plays it

  Rule: Cards slide over the map on small screens

    Background:
      Given the window is at most 1260px wide or 520px tall

    Scenario: Open a drawer
      When I tap the "MYSORE" or "BRITISH" tab
      Then that side's cards slide over the map

    Scenario Outline: Close a drawer
      Given a drawer is open
      When I <action>
      Then the drawer closes

      Examples:
        | action                             |
        | tap outside it                     |
        | press Escape                       |
        | play a card                        |
        | select a card that has map targets |

    Scenario: Keep the drawer open to draw
      Given a drawer is open on my turn to play a card
      When I select a card that can only draw
      Then the drawer stays open so I can tap the used card
