import os
print(open(os.path.join(os.path.dirname(__file__),'secret.txt')).read(),end='')
