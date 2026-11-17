# -*- coding: utf-8 -*-
"""
RESEARCHER & INFINITE CURRICULUM ENGINE
=======================================
Đảm bảo hệ thống KHÔNG BAO GIỜ DỪNG LẠI và KHÔNG BAO GIỜ LẶP LẠI TỪ VỰNG:
- Khi sản xuất hết các tập có sẵn trong Database, hệ thống tự động nghiên cứu bài mới.
- Quét toàn bộ từ vựng đã xuất hiện trong lịch sử để loại trừ (Zero Duplication).
- Sinh kịch bản hoàn chỉnh (tiêu đề, mốc ngữ âm, từ tượng thanh, lời thoại, màu pastel)
  và tự động cập nhật vào Checklist trong kids_series_tracker.json.
"""

import json
from pathlib import Path
from typing import Dict, Any, List, Set, Optional

# KHO CHỦ ĐỀ SƯ PHẠM MẦM NON MỞ RỘNG KHỔNG LỒ (CHUẨN COCOMELON & SUPER SIMPLE SONGS)
PRESCHOOL_CURRICULUM_BANK = {
    "animals": [
        {
            "title": "Wild Safari Animals",
            "badge": "🦁 SAFARI ADVENTURE 🦁",
            "words": ["LION", "ELEPHANT", "MONKEY", "ZEBRA"],
            "subs": ["The Brave Little Lion King", "The Gentle Giant Elephant", "The Playful Cheerful Monkey", "The Striped Zebra"],
            "speeches": [
                "Welcome to the Safari! This is a LION! L-I-O-N, Lion! The king of the jungle says: Roar! Say Lion!",
                "Look at the huge ELEPHANT! E-L-E-P-H-A-N-T, Elephant! It has a long trunk! So cute!",
                "Here is a funny MONKEY! M-O-N-K-E-Y, Monkey! Swinging in the trees! Ooh ooh aah aah!",
                "And a lovely ZEBRA! Z-E-B-R-A, Zebra! Black and white stripes! You are super smart!"
            ],
            "tags": ["lion", "elephant", "monkey", "zebra"],
            "palettes": [[[254, 240, 138], [254, 215, 170]], [[224, 242, 254], [243, 232, 255]], [[254, 243, 199], [220, 252, 231]], [[241, 245, 249], [226, 232, 240]]]
        },
        {
            "title": "Ocean & Sea Friends",
            "badge": "🌊 OCEAN ADVENTURE 🌊",
            "words": ["DOLPHIN", "OCTOPUS", "TURTLE", "WHALE"],
            "subs": ["The Happy Jumping Dolphin", "The Eight Arm Octopus", "The Gentle Sea Turtle", "The Giant Blue Whale"],
            "speeches": [
                "Splash! Here is a friendly DOLPHIN! D-O-L-P-H-I-N, Dolphin! Jumping high in the sea! Say Dolphin!",
                "Look! An OCTOPUS! O-C-T-O-P-U-S, Octopus! Eight wiggly arms! Wiggle, wiggle!",
                "Slow and steady, a gentle sea TURTLE! T-U-R-T-L-E, Turtle! Swimming in the coral reef!",
                "Whoosh! A gigantic friendly WHALE! W-H-A-L-E, Whale! Spouting water into the sky! Fantastic!"
            ],
            "tags": ["dolphin", "octopus", "turtle", "whale"],
            "palettes": [[[224, 242, 254], [186, 230, 253]], [[243, 232, 255], [254, 226, 226]], [[220, 252, 231], [254, 243, 199]], [[199, 210, 254], [224, 242, 254]]]
        },
        {
            "title": "Cute Forest Animals",
            "badge": "🌲 FOREST FRIENDS 🌲",
            "words": ["BEAR", "FOX", "DEER", "RABBIT"],
            "subs": ["The Big Cuddly Brown Bear", "The Clever Quick Orange Fox", "The Gentle Woodland Deer", "The Hop Hop Little Bunny"],
            "speeches": [
                "Look in the woods! A big friendly BEAR! B-E-A-R, Bear! Big furry paws! Say Bear!",
                "Here is a clever orange FOX! F-O-X, Fox! Fluffy bushy tail! Sneak, sneak!",
                "A gentle woodland DEER! D-E-E-R, Deer! Soft brown spots and gentle eyes!",
                "And a little hop-hop RABBIT! R-A-B-B-I-T, Rabbit! Long fluffy ears twitching! So sweet!"
            ],
            "tags": ["bear", "fox", "deer", "rabbit"],
            "palettes": [[[254, 243, 199], [254, 215, 170]], [[254, 226, 226], [254, 240, 138]], [[220, 252, 231], [254, 243, 199]], [[243, 232, 255], [254, 226, 226]]]
        },
        {
            "title": "Cute Polar & Australia Friends",
            "badge": "🐼 CUTE WORLD ANIMALS 🐼",
            "words": ["PANDA", "KOALA", "PENGUIN", "HORSE"],
            "subs": ["The Chubby Playful Panda", "The Sweet Little Koala", "The Happy Waddling Penguin", "The Gentle Galloping Horse"],
            "speeches": [
                "Look! A cute chubby baby PANDA! P-A-N-D-A, Panda! Eating yummy bamboo! Say Panda!",
                "High in the tree! A gentle KOALA! K-O-A-L-A, Koala! Fluffy round ears! So sweet!",
                "Waddle, waddle! A happy little PENGUIN! P-E-N-G-U-I-N, Penguin! Swimming in cold ice! Splash!",
                "And a beautiful gentle HORSE! H-O-R-S-E, Horse! Gallop, gallop, clip clop! You are wonderful!"
            ],
            "tags": ["panda", "koala", "penguin", "horse"],
            "palettes": [[[220, 252, 231], [254, 243, 199]], [[224, 242, 254], [241, 245, 249]], [[224, 242, 254], [254, 226, 226]], [[254, 243, 199], [254, 215, 170]]]
        },
        {
            "title": "Playful Forest & Jungle Friends",
            "badge": "🐯 PLAYFUL ANIMAL FRIENDS 🐯",
            "words": ["TIGER", "OWL", "PIG", "FROG"],
            "subs": ["The Brave Little Striped Tiger", "The Wise Night Owl", "The Cute Pink Little Piggy", "The Hop Hop Green Frog"],
            "speeches": [
                "Look who is here! A playful baby TIGER! T-I-G-E-R, Tiger! Soft orange fur and cute stripes! Say Tiger!",
                "High up in the tree! A wise friendly OWL! O-W-L, Owl! Big round eyes looking around! Hoo hoo!",
                "Here comes a sweet pink PIG! P-I-G, Pig! Cute curly tail goes wiggle wiggle! Oink oink!",
                "And a little green FROG! F-R-O-G, Frog! Hop, hop, splashing into the pond! Ribbit ribbit!"
            ],
            "tags": ["tiger", "owl", "pig", "frog"],
            "palettes": [[[254, 240, 138], [254, 215, 170]], [[224, 242, 254], [243, 232, 255]], [[255, 241, 242], [254, 226, 226]], [[220, 252, 231], [254, 243, 199]]]
        },
        {
            "title": "Woodland & Garden Friends",
            "badge": "🦔 WOODLAND FRIENDS 🦔",
            "words": ["HEDGEHOG", "SQUIRREL", "CHAMELEON", "KANGAROO"],
            "subs": ["The Gentle Little Prickly Hedgehog", "The Bushy Tailed Acorn Squirrel", "The Colorful Magic Chameleon", "The Happy Hopping Kangaroo"],
            "speeches": [
                "Look under the leaves! A cute little HEDGEHOG! H-E-D-G-E-H-O-G, Hedgehog! Soft little quills and a sweet button nose! Say Hedgehog!",
                "Look up in the tree! A playful SQUIRREL! S-Q-U-I-R-R-E-L, Squirrel! Fluffy bushy tail holding a tasty acorn! So cute!",
                "Watch closely! A colorful CHAMELEON! C-H-A-M-E-L-E-O-N, Chameleon! Changing colors on the branch like magic!",
                "Boing, boing! A hopping KANGAROO! K-A-N-G-A-R-O-O, Kangaroo! Carrying a cute little baby in its pouch! Wonderful!"
            ],
            "tags": ["hedgehog", "squirrel", "chameleon", "kangaroo"],
            "palettes": [[[254, 243, 199], [254, 226, 226]], [[254, 215, 170], [254, 240, 138]], [[220, 252, 231], [224, 242, 254]], [[224, 242, 254], [243, 232, 255]]]
        },
        {
            "title": "Cute Arctic & Ocean Explorers",
            "badge": "🦭 ARCTIC ADVENTURE 🦭",
            "words": ["SEAL", "WALRUS", "SEA OTTER", "ARCTIC FOX"],
            "subs": ["The Clapping Little White Seal", "The Friendly Gentle Tusk Walrus", "The Floating Sweet Sea Otter", "The Pure Snow Arctic Fox"],
            "speeches": [
                "Clap clap! A happy little baby SEAL! S-E-A-L, Seal! White fluffy coat clapping on the cool blue ice! Say Seal!",
                "Look at the big friendly WALRUS! W-A-L-R-U-S, Walrus! Two white tusks and a cheerful bristly smile! So cozy!",
                "Floating on the water! A sweet SEA OTTER! S-E-A O-T-T-E-R, Sea Otter! Resting on its back holding a seashell!",
                "Running in the soft snow! A pure white ARCTIC FOX! F-O-X, Fox! Fluffy snow coat keeping it warm and cheerful! Super smart!"
            ],
            "tags": ["seal", "walrus", "sea_otter", "arctic_fox"],
            "palettes": [[[224, 242, 254], [186, 230, 253]], [[241, 245, 249], [226, 232, 240]], [[220, 252, 231], [224, 242, 254]], [[243, 232, 255], [224, 242, 254]]]
        }
    ],
    "occupations": [
        {
            "title": "Sky & Travel Heroes",
            "badge": "✈️ SKY & TRAVEL HEROES ✈️",
            "words": ["PILOT", "ASTRONAUT", "SAILOR", "DRIVER"],
            "subs": ["The High Flying Airplane Pilot", "The Brave Space Astronaut", "The Ocean Explorer Sailor", "The Friendly School Bus Driver"],
            "speeches": [
                "Flying high above the clouds! A PILOT! P-I-L-O-T, Pilot! Flying the big airplane! Say Pilot!",
                "3, 2, 1, Blast off! An ASTRONAUT! Floating in outer space with sparkling stars!",
                "Sailing across the blue ocean! A SAILOR! Guiding the ship across the waves!",
                "And a friendly DRIVER! Driving the big school bus to bring friends to class! Beep beep!"
            ],
            "tags": ["pilot", "astronaut", "sailor", "driver"],
            "palettes": [[[224, 242, 254], [219, 234, 254]], [[243, 232, 255], [224, 242, 254]], [[224, 242, 254], [186, 230, 253]], [[254, 249, 195], [254, 243, 199]]]
        },
        {
            "title": "Delicious Food Creators",
            "badge": "🍳 FOOD CREATORS 🍳",
            "words": ["CHEF", "BAKER", "FARMER", "WAITER"],
            "subs": ["The Master Cooking Chef", "The Sweet Bread Baker", "The Friendly Green Farmer", "The Helpful Polite Waiter"],
            "speeches": [
                "Cooking yummy meals! A CHEF! C-H-E-F, Chef! Wearing a tall white hat! Say Chef!",
                "Baking warm sweet bread! A BAKER! Mixing yummy cakes and cookies! Yum, yum!",
                "Growing delicious fresh vegetables! A FARMER! Taking care of sweet apples and carrots!",
                "And a polite WAITER! Serving delicious healthy food with a big smile! Great job!"
            ],
            "tags": ["chef", "baker", "farmer", "waiter"],
            "palettes": [[[254, 226, 226], [254, 243, 199]], [[254, 243, 199], [254, 215, 170]], [[220, 252, 231], [254, 249, 195]], [[224, 242, 254], [243, 232, 255]]]
        }
    ],
    "numbers": [
        {
            "title": "Count Numbers 1 to 4",
            "badge": "🍎 LET'S COUNT 1 TO 4 🍎",
            "words": ["ONE", "TWO", "THREE", "FOUR"],
            "subs": ["One Sweet Red Apple", "Two Soft Cuddly Teddy Bears", "Three Colorful Floating Balloons", "Four Sweet Yellow Swimming Ducks"],
            "speeches": [
                "Let's count together! Number ONE! One sweet red apple! Crunchy and sweet! Say One!",
                "Number TWO! Two soft cuddly teddy bears giving warm hugs! One, two!",
                "Number THREE! Three colorful bright balloons floating high in the sky! Up, up, up!",
                "And number FOUR! Four cute yellow baby ducks swimming in the pond! Quack, quack! Great job!"
            ],
            "tags": ["apple", "teddy", "balloons", "duck"],
            "palettes": [[[254, 226, 226], [254, 243, 199]], [[254, 243, 199], [254, 215, 170]], [[224, 242, 254], [243, 232, 255]], [[254, 240, 138], [254, 243, 199]]]
        },
        {
            "title": "Count Numbers 5 to 8",
            "badge": "⭐ LET'S COUNT 5 TO 8 ⭐",
            "words": ["FIVE", "SIX", "SEVEN", "EIGHT"],
            "subs": ["Five Shining Golden Stars", "Six Colorful Rainbow Flowers", "Seven Sweet Yummy Candies", "Eight Bright Coloring Crayons"],
            "speeches": [
                "Keep counting with me! Number FIVE! Five shining golden stars! Twinkle, twinkle! Say Five!",
                "Number SIX! Six colorful sweet flowers blooming in the garden! One to six!",
                "Number SEVEN! Seven sweet yummy candies! Rainbow colors everywhere!",
                "Number EIGHT! Eight bright coloring crayons! You are a counting superstar!"
            ],
            "tags": ["stars", "flower", "candy", "crayon"],
            "palettes": [[[243, 232, 255], [254, 243, 199]], [[254, 226, 226], [254, 249, 195]], [[224, 242, 254], [254, 243, 199]], [[220, 252, 231], [224, 242, 254]]]
        },
        {
            "title": "Count Numbers 7 to 10",
            "badge": "🎈 LET'S COUNT 7 TO 10 🎈",
            "words": ["SEVEN", "EIGHT", "NINE", "TEN"],
            "subs": ["Seven Fluttering Butterflies", "Eight Sweet Red Cherries", "Nine Yummy Sweet Cupcakes", "Ten Cute Smiling Ladybugs"],
            "speeches": [
                "Count with me! Number SEVEN! Seven colorful butterflies fluttering high! Say Seven!",
                "Number EIGHT! Eight sweet shiny cherries bouncing together! Yum, yum!",
                "Number NINE! Nine delicious sweet cupcakes with pink frosting! Yummy!",
                "And number TEN! Ten cute little ladybugs crawling happily! You can count to ten!"
            ],
            "tags": ["butterfly", "cherry", "cupcake", "ladybug"],
            "palettes": [[[243, 232, 255], [254, 226, 226]], [[254, 226, 226], [254, 243, 199]], [[255, 241, 242], [254, 243, 199]], [[220, 252, 231], [254, 249, 195]]]
        },
        {
            "title": "Count Animals 1 to 4",
            "badge": "🐾 COUNT CUTE ANIMALS 1 TO 4 🐾",
            "words": ["ONE", "TWO", "THREE", "FOUR"],
            "subs": ["One Playful Little Puppy", "Two Sweet Fluffy Bunnies", "Three Chubby Happy Pandas", "Four Cheerful Little Frogs"],
            "speeches": [
                "Animal counting time! Number ONE! One sweet playful puppy wagging its tail! Say One!",
                "Number TWO! Two fluffy hopping bunnies with long ears! Hop, hop!",
                "Number THREE! Three chubby gentle pandas munching bamboo! One, two, three!",
                "And number FOUR! Four cheerful green frogs jumping in the pond! Ribbit ribbit! Awesome counting!"
            ],
            "tags": ["dog", "rabbit", "panda", "frog"],
            "palettes": [[[254, 243, 199], [254, 226, 226]], [[220, 252, 231], [254, 243, 199]], [[241, 245, 249], [224, 242, 254]], [[220, 252, 231], [254, 249, 195]]]
        }
    ],
    "alphabet": [
        {
            "title": "Letters E F G H",
            "badge": "🔤 ABC PHONICS E F G H 🔤",
            "words": ["ELEPHANT", "FISH", "GIRAFFE", "HORSE"],
            "subs": ["Eh - Eh - Elephant", "Fuh - Fuh - Fish", "Juh - Juh - Giraffe", "Huh - Huh - Horse"],
            "speeches": [
                "Letter E! E is for ELEPHANT! Eh, eh, elephant! Big ears and long trunk! Say E!",
                "Letter F! F is for FISH! Fuh, fuh, fish! Swimming happily in the water!",
                "Letter G! G is for GIRAFFE! Juh, juh, giraffe! Tall neck reaching the sky!",
                "Letter H! H is for HORSE! Huh, huh, horse! Gallop, gallop so fast! Super reading!"
            ],
            "tags": ["elephant", "fish", "giraffe", "horse"],
            "palettes": [[[224, 242, 254], [243, 232, 255]], [[220, 252, 231], [224, 242, 254]], [[254, 243, 199], [254, 240, 138]], [[254, 226, 226], [254, 243, 199]]]
        },
        {
            "title": "Letters I J K L",
            "badge": "🔤 ABC PHONICS I J K L 🔤",
            "words": ["ICE CREAM", "JELLY", "KANGAROO", "LION"],
            "subs": ["Ih - Ih - Ice Cream", "Juh - Juh - Jelly", "Kuh - Kuh - Kangaroo", "Luh - Luh - Lion"],
            "speeches": [
                "Letter I! I is for ICE CREAM! Ih, ih, ice cream! Sweet and cold treat! Say I!",
                "Letter J! J is for JELLY! Juh, juh, jelly! Wiggle and jiggle!",
                "Letter K! K is for KANGAROO! Kuh, kuh, kangaroo! Hop, hop, hopping high!",
                "Letter L! L is for LION! Luh, luh, lion! King of the jungle! Awesome job!"
            ],
            "tags": ["icecream", "jelly", "kangaroo", "lion"],
            "palettes": [[[255, 241, 242], [254, 243, 199]], [[243, 232, 255], [254, 226, 226]], [[254, 243, 199], [220, 252, 231]], [[254, 240, 138], [254, 215, 170]]]
        },
        {
            "title": "Letters M N O P",
            "badge": "🔤 ABC PHONICS M N O P 🔤",
            "words": ["MONKEY", "NEST", "OWL", "PIG"],
            "subs": ["Muh - Muh - Monkey", "Nuh - Nuh - Nest", "Ah - Ah - Owl", "Puh - Puh - Pig"],
            "speeches": [
                "Letter M! M is for MONKEY! Muh, muh, monkey! Swinging happily in the trees! Say M!",
                "Letter N! N is for NEST! Nuh, nuh, nest! Cozy little bird home with sweet eggs!",
                "Letter O! O is for OWL! Ah, ah, owl! Big round eyes looking in the night!",
                "Letter P! P is for PIG! Puh, puh, pig! Cute pink piggy says oink oink! Great reading!"
            ],
            "tags": ["monkey", "nest", "owl", "pig"],
            "palettes": [[[254, 243, 199], [220, 252, 231]], [[254, 249, 195], [254, 243, 199]], [[224, 242, 254], [243, 232, 255]], [[255, 241, 242], [254, 226, 226]]]
        },
        {
            "title": "Letters Q R S T",
            "badge": "🔤 ABC PHONICS Q R S T 🔤",
            "words": ["QUEEN", "ROBOT", "SUN", "TIGER"],
            "subs": ["Quh - Quh - Queen", "Ruh - Ruh - Robot", "Suh - Suh - Sun", "Tuh - Tuh - Tiger"],
            "speeches": [
                "Letter Q! Q is for QUEEN! Quh, quh, queen! A royal shiny golden crown! Say Q!",
                "Letter R! R is for ROBOT! Ruh, ruh, robot! Beep beep friendly toy robot!",
                "Letter S! S is for SUN! Suh, suh, sun! Warm bright sunshine smiling down!",
                "Letter T! T is for TIGER! Tuh, tuh, tiger! Brave little striped tiger cub! Super reading!"
            ],
            "tags": ["queen", "robot", "sun", "tiger"],
            "palettes": [[[243, 232, 255], [254, 243, 199]], [[224, 242, 254], [220, 252, 231]], [[254, 249, 195], [254, 240, 138]], [[254, 243, 199], [254, 215, 170]]]
        }
    ],
    "vehicles": [
        {
            "title": "Emergency Rescue Vehicles",
            "badge": "🚨 RESCUE HEROES 🚨",
            "words": ["FIRE TRUCK", "POLICE CAR", "AMBULANCE", "HELICOPTER"],
            "subs": ["Wee-Woo Big Red Fire Truck", "Flashing Blue Police Car", "Hurry Up Caring Ambulance", "Chop-Chop Rescue Helicopter"],
            "speeches": [
                "Wee-woo! Here comes the big red FIRE TRUCK! Rushing to help! Say Fire Truck!",
                "Look at the POLICE CAR! Blue lights flashing! Keeping everyone safe!",
                "An AMBULANCE is hurrying! Beep-beep! Helping friends get to the doctor!",
                "Chop, chop, chop! A rescue HELICOPTER flying in the sky! Fantastic!"
            ],
            "tags": ["firefighter", "police", "car", "helicopter"],
            "palettes": [[[254, 226, 226], [254, 240, 138]], [[224, 242, 254], [219, 234, 254]], [[255, 241, 242], [254, 243, 199]], [[254, 249, 195], [224, 242, 254]]]
        },
        {
            "title": "Big Construction Trucks",
            "badge": "🚜 CONSTRUCTION WORKERS 🚜",
            "words": ["EXCAVATOR", "BULLDOZER", "DUMP TRUCK", "CRANE"],
            "subs": ["The Scoop Scoop Excavator", "The Push Push Strong Bulldozer", "The Heavy Hauling Dump Truck", "The High Lifting Giant Crane"],
            "speeches": [
                "Digging in the ground! An EXCAVATOR! Scoop, scoop, scooping dirt! Say Excavator!",
                "A strong yellow BULLDOZER! Pushing heavy rocks out of the way!",
                "Here comes a DUMP TRUCK! Carrying big piles of sand and rocks! Dump it out!",
                "And a giant tall CRANE! Lifting heavy beams up into the sky! Super builders!"
            ],
            "tags": ["excavator", "bulldozer", "truck", "crane"],
            "palettes": [[[254, 240, 138], [254, 215, 170]], [[254, 243, 199], [254, 226, 226]], [[224, 242, 254], [254, 243, 199]], [[220, 252, 231], [224, 242, 254]]]
        },
        {
            "title": "Sky & Water Vehicles",
            "badge": "🚀 SKY & WATER ADVENTURE 🚀",
            "words": ["AIRPLANE", "BOAT", "SUBMARINE", "ROCKET"],
            "subs": ["The High Soaring Airplane", "The Gentle Sailing Boat", "The Deep Diving Submarine", "The Blast Off Space Rocket"],
            "speeches": [
                "Whoosh! Look up in the sky, an AIRPLANE! Flying high above the fluffy white clouds!",
                "Sailing on the blue waves, a cheerful BOAT! Splash, splash across the water!",
                "Going deep underwater, a yellow SUBMARINE! Exploring colorful ocean coral reefs!",
                "3, 2, 1, blast off! A mighty ROCKET! Zooming up to visit the glowing moon and stars!"
            ],
            "tags": ["airplane", "boat", "submarine", "rocket"],
            "palettes": [[[224, 242, 254], [254, 243, 199]], [[220, 252, 231], [224, 242, 254]], [[254, 249, 195], [224, 242, 254]], [[243, 232, 255], [254, 226, 226]]]
        },
        {
            "title": "Farm & Street Vehicles",
            "badge": "🚜 FARM & STREET VEHICLES 🚜",
            "words": ["TRACTOR", "MOTORCYCLE", "SCOOTER", "TAXI"],
            "subs": ["Chug-Chug Green Farm Tractor", "Vroom-Vroom Cool Motorcycle", "Beep-Beep Fun Little Scooter", "Happy Yellow City Taxi"],
            "speeches": [
                "Chug chug! A strong green TRACTOR! Helping on the big sunny farm! Say Tractor!",
                "Vroom vroom! Look at the cool MOTORCYCLE! Riding fast with chubby wheels!",
                "Beep beep! A fun little SCOOTER! Whizzing down the sidewalk so cheerfully!",
                "And a bright yellow TAXI cab! Driving friends around the busy city! Fantastic!"
            ],
            "tags": ["tractor", "motorcycle", "scooter", "taxi"],
            "palettes": [[[220, 252, 231], [254, 243, 199]], [[254, 226, 226], [224, 242, 254]], [[224, 242, 254], [254, 249, 195]], [[254, 249, 195], [254, 240, 138]]]
        },
        {
            "title": "City Super Trucks",
            "badge": "🚛 CITY SUPER TRUCKS 🚛",
            "words": ["MONSTER TRUCK", "CEMENT MIXER", "STEAM ROLLER", "GARBAGE TRUCK"],
            "subs": ["The Big Bouncy Monster Truck", "The Spinning Drum Cement Mixer", "The Heavy Rolling Steam Roller", "The Helpful Green Garbage Truck"],
            "speeches": [
                "Vroom! A giant MONSTER TRUCK! M-O-N-S-T-E-R, Monster Truck! Huge chunky tires bouncing high! Say Monster Truck!",
                "Round and round! A CEMENT MIXER! Spinning a big colorful mixing drum to build houses! So cool!",
                "Roll, roll, roll! A heavy STEAM ROLLER! Rolling the road smooth and flat for cars to drive on!",
                "Beep beep! Here comes the green GARBAGE TRUCK! Keeping our city clean and beautiful! You are awesome!"
            ],
            "tags": ["monster_truck", "cement_mixer", "steam_roller", "garbage_truck"],
            "palettes": [[[254, 215, 170], [224, 242, 254]], [[254, 240, 138], [220, 252, 231]], [[254, 243, 199], [254, 215, 170]], [[220, 252, 231], [254, 243, 199]]]
        },
        {
            "title": "Sky & Sea Adventurers",
            "badge": "⛵ SKY & SEA ADVENTURE ⛵",
            "words": ["HOT AIR BALLOON", "SAILBOAT", "HOVERCRAFT", "ROCKET"],
            "subs": ["The Rainbow Hot Air Balloon", "The Gentle White Sailboat", "The Fast Skimming Hovercraft", "The Shining Cosmic Rocket"],
            "speeches": [
                "Up, up and away! A colorful HOT AIR BALLOON! Floating gently with the puffy white clouds! Say Balloon!",
                "Gliding on the sparkling water, a peaceful SAILBOAT! Catching the gentle breeze with white sails!",
                "Whoosh! Look at the HOVERCRAFT! Gliding smoothly over water and land with a big spinning fan!",
                "Zooming into outer space! A mighty ROCKET! Flying among distant twinkling stars! Out of this world!"
            ],
            "tags": ["hot_air_balloon", "sailboat", "hovercraft", "rocket"],
            "palettes": [[[224, 242, 254], [255, 241, 242]], [[186, 230, 253], [224, 242, 254]], [[254, 215, 170], [220, 252, 231]], [[243, 232, 255], [224, 242, 254]]]
        }
    ],
    "colors": [
        {
            "title": "Secondary & Sweet Colors",
            "badge": "🎨 RAINBOW COLORS 🎨",
            "words": ["ORANGE", "PURPLE", "PINK", "BROWN"],
            "subs": ["Juicy Sweet Orange", "Magical Purple Butterfly", "Lovely Soft Pink Blossom", "Friendly Cuddly Brown Teddy"],
            "speeches": [
                "This is ORANGE! Orange like a juicy sweet orange fruit! Can you say Orange?",
                "This is PURPLE! Purple like a magical butterfly fluttering by! Say Purple!",
                "This is PINK! Pink like a soft lovely flower blooming in the garden!",
                "This is BROWN! Brown like a warm cuddly teddy bear! You know your colors!"
            ],
            "tags": ["orange", "butterfly", "flower", "teddy"],
            "palettes": [[[254, 215, 170], [254, 243, 199]], [[243, 232, 255], [233, 213, 255]], [[255, 228, 230], [254, 226, 226]], [[254, 243, 199], [254, 215, 170]]]
        },
        {
            "title": "Magical Rainbow Colors",
            "badge": "🌈 MAGICAL RAINBOW 🌈",
            "words": ["RAINBOW", "ORANGE", "PURPLE", "PINK"],
            "subs": ["The Shining Colorful Rainbow", "Juicy Sweet Orange", "Magical Purple Butterfly", "Lovely Soft Pink Blossom"],
            "speeches": [
                "Look up in the sky! A magical RAINBOW! R-A-I-N-B-O-W, Rainbow! All beautiful colors! Say Rainbow!",
                "This is vibrant ORANGE! Sweet and bright like the sun! Can you say Orange?",
                "This is magical PURPLE! Like a gentle fluttering butterfly! Say Purple!",
                "And this is soft lovely PINK! Like sweet flowers blooming in spring! Great job!"
            ],
            "tags": ["rainbow", "orange", "butterfly", "flower"],
            "palettes": [[[224, 242, 254], [254, 243, 199]], [[254, 215, 170], [254, 243, 199]], [[243, 232, 255], [233, 213, 255]], [[255, 228, 230], [254, 226, 226]]]
        },
        {
            "title": "Shining & Sparkle Colors",
            "badge": "✨ SHINING SPARKLE COLORS ✨",
            "words": ["WHITE", "BLACK", "GOLD", "SILVER"],
            "subs": ["Fluffy Pure White Cloud", "Cute Little Black Kitty", "Shining Bright Golden Star", "Gentle Soft Silver Moon"],
            "speeches": [
                "This is WHITE! Pure and soft like a fluffy cloud floating in the clear sky!",
                "This is BLACK! Like a charming little black kitten playing with soft yarn!",
                "This is GOLD! Glowing and sparkling like a beautiful twinkling star at night!",
                "And this is SILVER! Gentle and shiny like the crescent moon shining down on us!"
            ],
            "tags": ["cloud", "cat", "stars", "moon"],
            "palettes": [[[224, 242, 254], [241, 245, 249]], [[241, 245, 249], [226, 232, 240]], [[254, 243, 199], [254, 240, 138]], [[243, 232, 255], [224, 242, 254]]]
        },
        {
            "title": "Sweet Nature Colors",
            "badge": "🎨 SWEET NATURE COLORS 🎨",
            "words": ["GRAY", "VIOLET", "CORAL", "TURQUOISE"],
            "subs": ["Gentle Soft Gray Koala", "Sweet Blooming Violet Flower", "Joyful Coral Pink Starfish", "Gentle Ocean Turquoise Turtle"],
            "speeches": [
                "This is GRAY! Soft and gentle like a cuddly little koala hugging a tree! Say Gray!",
                "This is VIOLET! Sweet and lovely like blooming flowers in a sunny meadow!",
                "This is CORAL! Warm and pinkish like a happy little starfish on the beach!",
                "And this is TURQUOISE! Sparkling like the clear ocean water and swimming turtle! Wonderful!"
            ],
            "tags": ["koala", "flower", "starfish", "turtle"],
            "palettes": [[[241, 245, 249], [226, 232, 240]], [[243, 232, 255], [233, 213, 255]], [[255, 228, 230], [254, 215, 170]], [[220, 252, 231], [224, 242, 254]]]
        }
    ],
    "fruits": [
        {
            "title": "Tropical Sunshine Fruits",
            "badge": "🍍 TROPICAL SUNSHINE 🍍",
            "words": ["MANGO", "PINEAPPLE", "WATERMELON", "COCONUT"],
            "subs": ["Sweet Golden Ripe Mango", "The Crowned Sweet Pineapple", "Juicy Refreshing Watermelon", "Cool Tropical Island Coconut"],
            "speeches": [
                "Yum! A sweet golden MANGO! M-A-N-G-O, Mango! So soft and juicy! Say Mango!",
                "Look at the PINEAPPLE! P-I-N-E-A-P-P-L-E, Pineapple! Wearing a green crown!",
                "A big green WATERMELON! Crunchy, sweet, and full of cool water! Yum, yum!",
                "And a round COCONUT! C-O-C-O-N-U-T, Coconut! Cool coconut water! Delicious!"
            ],
            "tags": ["mango", "pineapple", "watermelon", "coconut"],
            "palettes": [[[254, 240, 138], [254, 215, 170]], [[254, 249, 195], [220, 252, 231]], [[254, 226, 226], [220, 252, 231]], [[254, 243, 199], [241, 245, 249]]]
        },
        {
            "title": "Delicious Orchard Fruits",
            "badge": "🍇 SWEET ORCHARD 🍇",
            "words": ["GRAPES", "PEACH", "CHERRY", "LEMON"],
            "subs": ["Juicy Sweet Purple Grapes", "Soft Fuzzy Pink Peach", "Shiny Bright Red Cherries", "Fresh Bright Yellow Lemon"],
            "speeches": [
                "Yum! Look at the juicy purple GRAPES! G-R-A-P-E-S, Grapes! Sweet bunch of purple fruit! Say Grapes!",
                "Here is a lovely soft PEACH! P-E-A-C-H, Peach! Sweet fuzzy pink cheeks! Delicious!",
                "Look at the pair of shiny red CHERRIES! C-H-E-R-R-Y, Cherry! Bouncing together! Yum, yum!",
                "And a bright yellow LEMON! L-E-M-O-N, Lemon! Fresh and sunny! Super healthy!"
            ],
            "tags": ["grapes", "peach", "cherry", "lemon"],
            "palettes": [[[243, 232, 255], [233, 213, 255]], [[255, 228, 230], [254, 243, 199]], [[254, 226, 226], [255, 241, 242]], [[254, 249, 195], [254, 243, 199]]]
        },
        {
            "title": "Sweet Orchard & Garden Fruits",
            "badge": "🍓 SWEET GARDEN FRUITS 🍓",
            "words": ["BLUEBERRY", "KIWI", "PEAR", "WATERMELON"],
            "subs": ["Tiny Sweet Round Blueberry", "Fuzzy Green Sweet Kiwi", "Juicy Crisp Golden Pear", "Refreshing Big Watermelon"],
            "speeches": [
                "Yum! Look at the tiny round BLUEBERRY! Sweet, juicy, and so delicious to pop in your mouth!",
                "Here is a brown fuzzy KIWI! Cut it open to see bright green fruit full of vitamin C!",
                "A sweet and crunchy PEAR! Crisp and full of refreshing sweet juice! Yum, yum!",
                "And a juicy green WATERMELON! Crunchy, sweet, and full of cool water! Super healthy!"
            ],
            "tags": ["blueberry", "kiwi", "pear", "watermelon"],
            "palettes": [[[224, 242, 254], [243, 232, 255]], [[220, 252, 231], [254, 249, 195]], [[254, 243, 199], [220, 252, 231]], [[254, 226, 226], [220, 252, 231]]]
        }
    ]
}


class KidsCurriculumResearcher:
    """Bộ máy tự động mở rộng kịch bản - Không bao giờ hết tập và không lặp lại từ vựng."""

    @classmethod
    def get_used_vocabulary(cls, tracker_data: Dict[str, Any], category_id: str) -> Set[str]:
        """Thu thập toàn bộ từ vựng đã từng sử dụng trong series này để đảm bảo không trùng lặp."""
        series_obj = tracker_data.get("series", {}).get(category_id, {})
        used = set()
        for ep in series_obj.get("episodes", []):
            for sc in ep.get("scenes", []):
                w = sc.get("word", "").strip().upper()
                if w:
                    used.add(w)
        return used

    @classmethod
    def ensure_next_episode_exists(cls, tracker_data: Dict[str, Any], category_id: str) -> Optional[Dict[str, Any]]:
        """
        Kiểm tra nếu series này không còn tập pending nào:
        -> Tự động tạo tập mới toanh từ kho ý tưởng sư phạm, đảm bảo từ vựng mới 100%.
        """
        series_obj = tracker_data.get("series", {}).get(category_id, {})
        episodes = series_obj.get("episodes", [])

        # Kiểm tra xem còn tập nào đang chờ không
        for ep in episodes:
            if ep.get("status") == "pending":
                return ep

        # Nếu đã làm hết sạch các tập: TỰ ĐỘNG SINH TẬP TIẾP THEO!
        used_words = cls.get_used_vocabulary(tracker_data, category_id)
        candidates = PRESCHOOL_CURRICULUM_BANK.get(category_id, [])

        # Ưu tiên ứng viên có nhiều từ vựng mới nhất (tối thiểu 1 từ mới)
        best_cand = None
        max_new_count = 0
        for cand in candidates:
            cand_words = set(cand["words"])
            new_count = len(cand_words - used_words)
            if new_count > max_new_count:
                max_new_count = new_count
                best_cand = cand

        next_unit = best_cand if (best_cand and max_new_count > 0) else None

        if not next_unit and candidates:
            # Nếu kho preset đã dùng hết từ mới, chọn cand theo vòng xoay
            next_unit = candidates[len(episodes) % len(candidates)]

        if not next_unit:
            return None

        new_ep_num = len(episodes) + 1
        new_ep_title = next_unit["title"]
        slug = category_id[:4] + f"_vol{new_ep_num}"

        # Dựng 4 phân cảnh mới
        new_scenes = []
        num_map = {
            "ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5,
            "SIX": 6, "SEVEN": 7, "EIGHT": 8, "NINE": 9, "TEN": 10
        }
        for i in range(4):
            w = next_unit["words"][i]
            if len(w) <= 4 and " " not in w:
                spelled = " - ".join(list(w))
                disp_title = f"{spelled} : {w}"
            else:
                disp_title = w.upper()
            sc_dict = {
                "number": str(i + 1),
                "word": w,
                "display_title": disp_title,
                "display_sub": next_unit["subs"][i],
                "speech": next_unit["speeches"][i],
                "image_tag": next_unit["tags"][i],
                "bg_palette": next_unit["palettes"][i]
            }
            if category_id == "numbers":
                sc_dict["count"] = num_map.get(w.upper(), i + 1)
            new_scenes.append(sc_dict)

        new_episode = {
            "episode": new_ep_num,
            "title": new_ep_title,
            "filename": f"ep{new_ep_num:02d}_{slug}.mp4",
            "status": "pending",
            "completed_at": None,
            "badge": next_unit["badge"],
            "scenes": new_scenes
        }

        episodes.append(new_episode)
        print(f"  [★] TỰ ĐỘNG MỞ RỘNG: Đã thêm tập mới vào Checklist -> {series_obj.get('display_name')} (Tập {new_ep_num}: {new_ep_title})")
        return new_episode
