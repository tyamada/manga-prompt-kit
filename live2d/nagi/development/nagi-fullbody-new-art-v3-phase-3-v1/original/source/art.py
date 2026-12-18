"""Original path artwork in 640 x 1024 canvas units. No raster or motion inputs."""
from pathlib import Path
import sys
w=Path(sys.argv[1])
lines=[]
def draw(name,order,paths,target='root',mode='body',keys='Weight,Breath,Bow',side='-'):
    paths=';'.join(p.strip() for p in paths.strip().splitlines())
    lines.append('|'.join((name,target,mode,side,str(order),keys,paths)))
def face(name,order,paths,mode='fixed',keys='-',side='-'):
    draw(name,order,paths,'Face',mode,keys,side)
def oval(x,y,a,b,color):
    return f'{color} - 0 M {x-a} {y} C {x-a} {y-b*1.33} {x+a} {y-b*1.33} {x+a} {y} C {x+a} {y+b*1.33} {x-a} {y+b*1.33} {x-a} {y}'
draw('Back',10,"""
343249 201e35 1 M 320 76 C 249 76 262 132 235 232 C 219 303 173 397 207 444 Q 199 407 211 388 Q 205 431 248 474 L 242 443 Q 282 472 323 451 Q 382 474 418 414 L 415 447 C 466 406 416 302 401 222 C 378 134 390 76 320 76 Z
514e6d - 0 M 276 105 Q 268 225 219 347 Q 268 258 276 101 M 369 97 Q 380 244 429 357 Q 389 214 369 97
27253b - 0 M 294 130 Q 297 275 252 375 L 380 354 Q 331 187 353 127 Z
""",mode='hair',keys='Weight,Breath,Bow,Hair')
for side in 'RL':
    draw('Leg'+side,20,"""
ffdbc8 533c42 1 M 249 543 Q 250 588 267 655 C 262 692 252 719 258 762 L 302 762 Q 308 724 300 673 L 314 552 Z
e6ae99 - 0 M 249 557 L 313 571 L 308 599 Q 284 584 254 583 Z M 267 671 Q 282 694 297 670 Q 283 704 267 671
27253a 19182c 1 M 256 749 Q 275 758 303 750 C 310 798 292 872 298 935 L 265 938 Q 271 898 259 825 Q 252 787 256 749 Z
38364d - 0 M 259 757 Q 271 764 279 761 Q 263 785 276 899 Q 254 787 259 757
503734 211d27 1.4 M 267 920 Q 279 926 297 920 Q 312 950 303 971 C 297 988 260 983 259 971 Q 257 951 267 920 Z
271e26 - 0 M 259 963 Q 270 982 305 965 Q 303 983 277 981 Q 259 980 259 963
- a87862 1.6 M 265 949 Q 275 939 296 944 M 267 935 Q 277 929 293 935 M 267 956 Q 274 950 281 950
""",side=side)
draw('Skirt',32,"""
39374f 201f32 1.4 M 269 383 Q 243 448 221 563 Q 316 592 419 563 Q 396 430 372 383 Z
26263b - 0 M 269 394 L 372 394 L 380 421 Q 316 402 262 418 Z
""")
for i in range(-5,6):
    x=320+i*9;y=578-(i*i)*.5;k=320+i*17
    draw('Pleat'+str(i+5),33,f'2b2a40 242337 .7 M {x} 401 L {k} {y} L {k+7} {y} Z\n- 55536a .85 M {x+1} 403 L {k+8} {y-2}')
draw('Blouse',40,"""
e2ddef 37334d 1 M 309 221 L 237 248 Q 243 279 254 327 Q 265 362 260 378 Q 268 400 373 389 L 382 377 Q 374 350 386 317 L 402 249 L 335 222 Z
b4adc9 - 0 M 247 266 Q 251 334 295 366 L 276 355 L 298 328 L 275 360 L 268 381 L 266 347 Z M 394 268 Q 388 353 350 370 L 369 347 L 353 314 Q 373 353 394 268 M 264 378 Q 303 392 328 377 Q 352 389 375 376 L 371 390 L 274 393 Z
- 918aa9 .8 M 317 253 L 316 384 M 324 251 L 324 381 M 278 374 Q 296 369 302 350 M 340 356 Q 352 363 361 381
f8f4fe - 0 M 238 249 L 300 228 L 286 238 Z M 344 232 L 400 250 L 378 248 Z
272638 1d1d32 1 M 267 385 Q 325 394 374 385 L 375 402 Q 323 411 265 401 Z
""")
for i in range(3):draw('Button'+str(i),42,oval(320,301+i*36,2.3,2.3,'948ea9')+'\n'+oval(320,300+i*36,1.65,1.6,'ffffff'))
draw('NeckSkin',44,"""
ffddcb 603f48 1 M 305 178 L 303 217 L 295 224 L 320 248 L 345 223 L 336 216 L 335 176 Z
dc9f87 - 0 M 305 187 L 335 186 L 335 201 Q 322 223 304 213 Z
""")
for side in 'RL':
    draw('Collar'+side,46,"""
f8f6ff 736c8b .9 M 303 207 L 295 217 L 284 258 L 310 232 L 320 243 Z
b8b3d0 - 0 M 286 258 L 310 232 L 317 241 L 311 238 Z
""",side=side)
    draw('Ribbon'+side,49,"""
215d71 1a3349 1 M 320 252 Q 308 234 286 250 L 296 268 L 308 264 L 294 278 L 313 288 L 321 254 Z
49869a - 0 M 291 250 Q 304 238 317 253 Q 303 248 291 250 M 313 259 L 300 277 L 306 280 Z
- 112e48 1 M 299 257 L 317 254 L 300 264
""",mode='ribbon',keys='Weight,Breath,Bow,Ribbon',side=side)
draw('Knot',50,'296477 13293d 1 M 313 249 Q 320 246 327 249 L 326 261 Q 320 264 314 261 Z')
for side in 'RL':
    def arm(part,order,paths,joint,style='fixed',keys='-'):
        draw(part+side,order,paths,joint+side,style,keys,side)
    arm('Upper',52,"""
e2deee 453e5b 1 M 231 253 Q 242 232 262 251 Q 271 260 259 287 L 249 389 Q 228 409 211 390 Q 221 308 231 253 Z
b3acc8 - 0 M 248 269 Q 265 302 244 375 L 229 364 L 240 354 Z M 212 383 L 227 358 L 219 382 Z
faf8ff - 0 M 232 255 Q 239 246 245 247 L 222 334 Z
- 88809d .8 M 237 277 L 236 327 M 225 347 Q 240 365 239 381
""",'Arm')
    arm('Lower',54,"""
e6e1f1 433c58 1 M 211 385 Q 225 362 249 390 Q 242 450 225 497 L 217 514 L 192 509 Q 186 492 196 455 Z
b5adc9 - 0 M 244 400 Q 237 463 219 499 L 205 491 L 218 491 L 214 472 Z M 197 463 L 204 442 L 226 414 Z
fffaff - 0 M 211 392 Q 222 379 231 384 L 214 397 L 200 450 Z
- 998eab 1 M 212 393 Q 229 381 239 405 M 198 490 Q 209 481 218 501
""",'Elbow')
    arm('Fingers',55,"""
ffddcb 573c43 1 M 196 510 L 214 513 Q 218 531 215 548 L 213 566 Q 208 569 207 561 L 206 547 L 198 564 L 202 588 Q 200 594 195 587 L 189 578 Q 194 599 188 591 Q 178 576 182 555 Z
- b07764 .9 M 189 579 L 187 560 M 196 586 L 193 562
e8ae96 - 0 M 195 518 L 213 518 L 213 529 L 193 526 Z
""",'Hand','rest','Palm'+side+(',Offer' if side=='R' else ''))
    arm('Palm',56,"""
ffdeca 553944 1 M 196 511 L 214 515 Q 214 532 222 540 L 229 554 Q 227 560 220 553 L 214 546 L 214 578 Q 210 587 207 577 L 205 556 L 202 587 Q 197 593 195 585 L 196 555 L 188 581 Q 182 588 182 577 L 188 552 L 177 567 Q 170 572 173 562 L 184 540 Z
eba68e - 0 M 195 521 L 213 523 L 211 530 L 191 527 Z M 195 540 Q 204 530 214 548 Q 208 542 195 540
- ca8e7d .8 M 190 547 Q 197 551 205 548 M 211 542 Q 201 538 202 532
""",'Hand','palm','Palm'+side)
    arm('Cuff',58,"""
f4f0ff 514860 1 M 191 495 L 222 503 L 217 524 L 189 517 Z
b5afc9 - 0 M 214 503 L 221 504 L 216 523 L 210 520 Z
- a19ab5 .7 M 193 513 L 217 519
""",'Elbow')
for side in 'RL':
    face('Ear'+side,71,"""
ffdaca 573845 1 M 277 150 Q 262 134 265 158 Q 274 177 281 169 Z
- c48578 1.4 M 268 151 Q 273 149 274 160
""",side=side)
draw('OfferPalm',56,"""
ffdfcc 5b3941 1 M 195 508 L 214 512 Q 211 534 207 547 L 199 567 Q 194 583 187 585 Q 184 586 185 580 L 183 581 Q 179 582 181 575 L 184 557 Q 186 547 189 541 L 184 549 Q 179 554 176 551 Q 175 549 180 541 L 190 528 Z
edb198 - 0 M 213 520 Q 210 544 202 554 L 191 576 L 196 556 Q 201 540 195 528 Z
- b87965 .9 M 185 580 L 192 558 M 181 576 L 188 555 M 190 541 Q 199 536 202 541
""",'HandR','palm','Offer','R')
face('FaceBase',72,"""
ffe1d2 49303a 1.3 M 320 66 C 262 66 269 138 278 165 C 281 179 295 190 317 201 Q 320 203 324 200 C 346 187 360 179 363 161 C 373 90 358 67 320 66 Z
efb8a4 - 0 M 278 156 Q 273 131 279 95 L 346 87 L 361 121 Q 354 104 337 103 L 323 141 L 306 130 L 286 136 Z
fad2c3 - 0 M 290 178 L 310 195 L 318 200 Q 302 190 290 178 M 358 163 Q 356 179 344 182 L 351 174 Z
""")
for side in 'RL':
    face('Cheek'+side,73,oval(290,162,9,2.6,'ffd3c5'),side=side)
    face('White'+side,76,"""
fffafb 876371 .55 M 281 145 Q 296 139 310 147 C 307 159 287 161 281 145
dcd9ed - 0 M 282 145 Q 295 140 309 147 L 308 150 Q 294 145 284 149 Z
""",'eye','Eye'+side+'Open',side)
    face('Iris'+side,78,'\n'.join([oval(297,149.5,7.5,7.7,'312d4c'),oval(297,150,6.6,6.8,'655f99'),oval(297,153.6,5.1,3,'9994d6'),oval(297,149,3,5,'342f53'),oval(294,146,1.8,1.45,'ffffff'),oval(300,153,1,.9,'e1deff')]),'iris','Eye'+side+'Open,EyeBallX,EyeBallY',side)
    face('Lash'+side,80,"""
241c33 - 0 M 279 141 L 284 143 Q 299 138 311 147 Q 294 141 284 147 L 286 151 L 278 144 L 282 145 Z
- 302238 .85 M 285 143 L 282 140 M 289 142 L 287 140
- 9f6e70 .65 M 284 153 Q 295 161 306 154
""",'lid','Eye'+side+'Open,Eye'+side+'Smile',side)
    face('Closed'+side,81,'302237 - 0 M 280 148 Q 294 153.5 310 149 Q 295 156 282 150 L 279 151 Z','closed','Eye'+side+'Open,Eye'+side+'Smile',side)
    face('Brow'+side,82,'443346 - 0 M 280 136 Q 291 129 307 134 L 308 136 Q 292 132 280 136','brow','Brow'+side+'Y,BrowAngle',side)
face('Nose',83,'- a26d66 .85 M 321 164 L 320.7 168\n- ffffff 1 M 321 161 L 321 163')
face('Mouth',84,'823e49 633240 .75 M 312 181 Q 321 173 330 181 Q 321 197 312 181 Z','mouth','MouthOpenY,MouthForm,MouthSmile')
face('Tongue',85,'e6918f - 0 M 316 185 Q 321 181 326 185 Q 321 190 316 185','inside','MouthOpenY,MouthForm,MouthSmile')
face('Teeth',86,'fff6f0 - 0 M 314 181 Q 320 175 328 181 Q 321 182 314 181','inside','MouthOpenY,MouthForm,MouthSmile')
for side in 'RL':
    face('Side'+side,88,"""
34334e 242036 .95 M 304 66 Q 245 76 273 170 Q 282 201 266 263 Q 254 325 292 351 Q 272 322 286 262 Q 295 208 276 157 L 281 126 Z
535171 - 0 M 276 165 Q 292 207 278 276 Q 269 310 286 342 Q 261 315 271 269 Q 287 204 276 165
- 1f1e36 1 M 284 224 Q 267 309 284 327 M 279 232 Q 255 305 279 335
""",'lock','Hair',side)
face('Crown',89,"""
383650 221f36 1.1 M 263 155 C 250 99 272 53 316 52 Q 329 49 338 56 C 368 59 391 107 375 157 L 364 145 Q 355 110 333 91 Q 309 126 273 133 Z
504f71 - 0 M 263 122 Q 267 60 314 56 Q 273 72 263 122 M 337 62 Q 367 74 376 123 Q 362 86 337 62
- 28243d 1.1 M 268 110 Q 279 61 319 55 M 333 63 Q 360 75 367 114 M 310 58 Q 342 46 358 72
""",'fringe','Hair')
face('FringeR',91,"""
393951 211f38 .85 M 326 57 C 293 54 264 103 274 162 Q 276 143 298 120 L 286 143 Q 319 119 326 57
656492 - 0 M 276 104 L 289 91 L 286 100 L 309 105 L 296 108 L 281 103 L 275 114 Z
- 25233d .85 M 281 136 Q 290 75 324 60 M 292 122 Q 303 90 311 87
""",'fringe','Hair')
face('FringeL',92,"""
393852 27243b .9 M 326 61 C 370 61 374 134 363 157 Q 365 123 333 90 L 334 114 Q 325 97 326 61
646192 - 0 M 343 96 L 346 91 L 350 97 L 361 88 L 366 102 L 361 98 L 356 104 L 350 100 Z
- 25223b 1 M 332 68 Q 356 88 362 128
""",'fringe','Hair')
face('FringeCenter',93,"""
393750 242039 .85 M 331 61 Q 302 82 300 140 L 310 120 L 305 142 L 317 128 Q 316 146 307 158 Q 337 144 330 90
5e5d86 - 0 M 306 102 Q 315 107 330 104 L 324 108 L 316 110 L 318 106 L 307 108 Z
- 222138 .85 M 327 76 Q 325 140 313 152 M 317 101 L 309 131
""",'fringe','Hair')
(w/'draw.txt').write_text('\n'.join(lines),encoding='ascii')
params={'Offer':(0,1,0),'AngleX':(-16,16,0),'AngleY':(-7,7,0),'AngleZ':(-15,15,0),'Weight':(-1,1,0),'Bow':(0,1,0),'Breath':(0,1,0),'Hair':(-1,1,0),'Ribbon':(-1,1,0),
        'MouthOpenY':(0,1,0),'MouthSmile':(-1,1,0),'MouthForm':(-1,1,0),'EyeBallX':(-1,1,0),'EyeBallY':(-1,1,0),'BrowAngle':(-1,1,0)}
for side in 'RL':
    params.update({'Arm'+side:(-100,100,0),'Elbow'+side:(-150,150,0),'Wrist'+side:(-90,90,0),'Palm'+side:(0,1,0),
                   'Eye'+side+'Open':(0,1,1),'Eye'+side+'Smile':(0,1,0),'Brow'+side+'Y':(-1,1,0)})
(w/'parameters.txt').write_text('\n'.join(' '.join(map(str,(k,*v))) for k,v in params.items()),encoding='ascii')
