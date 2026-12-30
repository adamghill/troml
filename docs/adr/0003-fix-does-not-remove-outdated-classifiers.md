# `--fix` does not remove outdated classifiers

`troml suggest --fix` adds classifiers, but only removes outdated ones with `--prune`. An outdated classifier means that the classifier and the requirement disagree, and `troml` cannot know which one is wrong: the requirement may have been raised by accident. Invalid classifiers are never changed, because the closest match is only a guess.

Legacy license classifiers are the exception. `--fix` removes them because the license is still declared in the standard field, so nothing is lost.
