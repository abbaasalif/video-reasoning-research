# Three answers and the frames behind them

These examples were selected after scoring to show what changes with different images. They cannot establish how often each failure occurs. Use the [full results](Tables.md) for that.

## A close view of the wrong moment

[Open the interactive evidence · local archive](../../../evidence/LOCAL.md) · [Compare uniform sampling · local archive](../../../evidence/LOCAL.md)

**Was the device already plugged in?** The correct option is B. Someone connects it during the video. Qwen4 answered C with the interactive selector, meaning that the device was connected from the start. It answered B with uniform sampling.

The overview already contains the relevant change. The socket is empty at 0 and 5 seconds. A hand approaches it around 10 seconds. The plug is in by 14.99 seconds.

[Eight shared frames showing the empty socket and then the connected device · local archive](../../../evidence/LOCAL.md)

Qwen4 requested the interval from roughly 20 to 25 seconds, then the upper left region. The close views show the plug clearly. Every added image is too late to show the transition.

[Close views from 20.49 to 23.82 seconds, after the connection · local archive](../../../evidence/LOCAL.md)

The fixed route includes a view of the hand at the socket at 12.16 seconds. Seeing the final state clearly did not settle when it began.

[Uniform sampling includes an earlier view of the hand by the outlet · local archive](../../../evidence/LOCAL.md)

## A useful close-up that confirms existing evidence

[Open the interactive evidence · local archive](../../../evidence/LOCAL.md) · [Compare uniform sampling · local archive](../../../evidence/LOCAL.md)

**What is hidden in the person's hand?** Claude Sonnet 4.6 answered “black-cap” with eight frames, changed to “sweet” with uniform sampling, and answered “black-cap” with the interactive views. The last tile enlarges the open palm at 2.24 seconds. This is a win against uniform sampling and a tie with the overview. The model could already answer from the overview.

[An enlarged view shows the object in the person's palm · local archive](../../../evidence/LOCAL.md)

## Several similar views leave a comparison unresolved

[Open the interactive evidence · local archive](../../../evidence/LOCAL.md) · [Compare uniform sampling · local archive](../../../evidence/LOCAL.md)

**Were all the containers placed the same way up?** The benchmark answer is mixed. Claude Sonnet 5.6 chose mixed with uniform sampling and upwards with interactive sampling. Its first request covered the full recording, but three of the four returned images fell between 1.50 and 1.90 seconds. The next four fell between 9.40 and 10.00 seconds.

[The second retrieval shows four images within six tenths of a second · local archive](../../../evidence/LOCAL.md)

The fixed route also shows the yellow cup being handled at 11.50 seconds. To answer correctly a reader must compare several containers, including the exception. The comparison shows what each reader saw. It cannot identify a single frame as the cause of an answer.

[Uniform views include the cup at 11.50 seconds · local archive](../../../evidence/LOCAL.md)
