# Wireless CarPlay on Ford SYNC 2 (Carlinkit CCPA)

**Status, 8 December 2026: works, with dropouts.** Wireless Apple CarPlay runs on the factory
SYNC 2 screen through a Carlinkit CCPA adapter. Now and then the music cuts out for about a
second and the picture freezes with it. With the iPhone on a cable to the same adapter, the same
kind of drive has no cuts. One car, two days of testing.

## The setup

| | |
|---|---|
| Adapter | Carlinkit **CCPA**, the "AutoKit" type for Android head units, with wireless CarPlay and Android Auto |
| Adapter firmware | 2026.07.31.1733CHYW |
| AutoKit on SYNC 2 | 2022.02.15.5897, installed by `s2am` with the sound patch and the microphone gate |
| AutoKit picture | 800×480 at 10 frames a second, software decoding, with `flash-tune` 253 ([PERFORMANCE.md](PERFORMANCE.md)) |
| Car | 2016 Ford Mondeo Mk5, 8" SYNC 2, software 3.10 (EU) |

The CCPA replaced a wired Carlinkit adapter that broke. Like the wired one, it talks to AutoKit
on SYNC 2 over the car's USB port, and the iPhone can also be connected to it with a cable. It is
not a "wired-to-wireless" adapter (2Air, U2W and the like): those only work in cars that already
have CarPlay.

## First connection: pair once over the cable

- **Seen:** 2026-12-07, the first time. AutoKit found the adapter, but wireless CarPlay stopped at
  "Connecting…" and the iPhone's Bluetooth connection to the adapter kept dropping.
- **What worked:** connect the iPhone to the adapter with a cable first. Then, on the iPhone,
  forget the adapter under *Settings → Wi-Fi* and under *Settings → Bluetooth*, and connect
  wirelessly again. Wireless CarPlay came up after that.

## Power

Ford publishes no current rating for SYNC 2's USB port. Owners report the USB 2.0 standard,
500 mA, and one measured about 450 mA. Carlinkit rates the CCPA at 5 V and 1 A input and 0.75 W
consumption (another manual says 0.25 W). On paper the port is enough.

- In the owner's videos the adapter never restarted: CarPlay stayed on the screen and never fell
  back to AutoKit's "connect the adapter" screen.
- **Not ruled out:** in wireless mode the adapter's radio draws more than over a cable, and a
  short dip at the port could disturb the radio without restarting the adapter. Carlinkit's own
  advice for CCPA disconnections includes adding a power cable
  ([Carlinkit](https://carlinkitcarplay.com/blogs/for-models-with-android-head-unit/ccpa-disconnection-and-music-not-playing-properly)).

## Dropouts: the music cuts out and the picture freezes

- **Seen:** 2026-12-07, wireless, Apple Maps guiding a route with Spotify playing. Three videos
  from the owner, analysed frame by frame and with the sound:
  - **The music cuts out hard for about 1.3 s**, then comes back about 15 dB quieter. Two cuts are
    on video; one came as the Maps banner changed from 900 m to 800 m.
  - **The picture freezes with it:** about half a second of still picture right after each cut.
    The rest of the time the map moves in bursts, with pauses of 0.3–0.5 s about once a second
    and some still runs of 1–2 s.
  - CarPlay stays on the screen throughout. The connection is not lost and nothing restarts.
  - No Maps voice can be heard in the videos (checked with speech recognition), only the music.
- Picture and sound stopping together means the stream from the adapter stalls, not only the
  sound.

### Test drives, 8 December

| Drive | Setup | Result |
|---|---|---|
| A | Wireless, Maps voice on | Cuts |
| B | Wireless, Maps voice set to *No Voice* | The same cuts |
| C | iPhone on a cable to the adapter, the iPhone's Bluetooth and Wi-Fi off | **No cuts.** Only the usual slowness from SYNC's processor |

What this shows:

- **Maps' spoken directions do not cause the cuts** (drive B).
- **SYNC's side carries the stream without cuts** (drive C): the same adapter, the same AutoKit
  and the same picture setting, so neither AutoKit nor the processor load at this setting causes
  them.
- **The cuts come with wireless mode:** the Wi-Fi link between the iPhone and the adapter, or
  something the adapter does only in wireless mode, such as drawing more power for its radio.
- The regular half-second pauses in the picture are most likely the known processor limit,
  which the cable drive shows as well ([PERFORMANCE.md](PERFORMANCE.md)).

A 45-minute processor-load log (`logger --load`) ran during the drives. Its result is not in yet.

## Next

1. **Extra power.** A USB Y cable whose second plug goes to a 12 V USB charger, so the adapter
   does not depend on SYNC's port alone. If the cuts stop, it was power.
2. **AutoKit's own settings, if this build has them.** Carlinkit's advice for music that does not
   play properly is *Advanced Settings → Media Delay* set to 1000, and for disconnections another
   *Render Mode*
   ([Carlinkit](https://carlinkitcarplay.com/blogs/for-models-with-android-head-unit/ccpa-disconnection-and-music-not-playing-properly),
   [AutoKit blog](https://autokitcarplay.com/blogs/autokit-blogs/how-to-remove-audio-lag-in-carplay-with-the-carlinkit-ccpa-dongle-autokit)).
   Their advice is written for the Android app; whether SYNC's AutoKit 2022.02.15 shows these
   settings is not checked yet.
3. **Placement.** If the adapter sits in a closed compartment, try it in the open, with the
   iPhone close by.

Until then, a cable from the iPhone to the adapter gives CarPlay without the cuts.
