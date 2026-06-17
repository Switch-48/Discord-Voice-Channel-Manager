import uuid
from discord import CategoryChannel, VoiceChannel

class VoiceChannelManager:
    management = {}
    
    @property
    def id(self):
        return self.__id

    @property
    def category(self):
        return self.__category
    
    @category.setter
    def category(self, value):
        self.__category = value
        return self.__category
    
    @property
    def name_template(self):
        return self.__name_template
    
    @name_template.setter
    def name_template(self, value):
        self.__name_template = value
        return self.__name_template
        
    @property
    def head(self):
        return self.__head
    
    @property
    def tail(self):
        return self.__tail
    
    @property
    def min_size(self):
        return self.__min_size
    
    @min_size.setter
    def min_size(self, value):
        if type(value) is not int:
            raise TypeError('min_size should be of type integer.')
        
        if value < 1:
            raise ValueError('min_size should be a positive integer higher than 1.')
        
        self.__min_size = value

    @property
    def max_size(self):
        return self.__max_size
    
    @max_size.setter
    def max_size(self, value):
        if value and type(value) is not int:
            raise TypeError('min_size should be of type integer.')
        
        if value and value < 1:
            raise ValueError('min_size should be a positive integer higher than 1.')
        
        self.__max_size = value
    
    @property
    def user_limit(self):
        return self.__user_limit
    
    @user_limit.setter
    def user_limit(self, value):
        self.__user_limit = value
    
    @property
    def channel_nodes(self):
        return self.__channel_nodes

    @property
    def channels(self):
        return self.__channels

    @classmethod
    def find_manager(cls, manager_id: int) -> VoiceChannelManager:
        pass

    def __init__(self, category: CategoryChannel, 
                 name_template: str | None=None, 
                 min_size: int=1, max_size: int | None=None, user_limit: int | None=None,
                 starting_node: VoiceChannelNode | None=None):
        self.category = category
        self.name_template = name_template if name_template else self.category.name
        self.user_limit = user_limit
        self.__channel_nodes = []
        self.__channel_nodes.append(starting_node)
        self.__channels = []
        self.__channels.append(starting_node.channel)     
        self.__head = starting_node
        self.__tail = starting_node
        if self.category.id not in VoiceChannelManager.management:
            VoiceChannelManager.management[self.category.id] = [self]
        else:
            VoiceChannelManager.management[self.category.id] += [self]
        self.__id = uuid.uuid4()
    
    def __iter__(self):
        self.__current_node = self.__head
        return self
    
    def __next__(self):
        if self.__current_node:
            output=self.__current_node
            self.__current_node = self.__current_node.next
            return output
        else:
            raise StopIteration
        
    async def add_channel(self, channel: VoiceChannel | None=None):
        if not channel:
            channel = await self.category.create_voice_channel(
                name=self.name_template + ' ' + str(len(self.channel_nodes) + 1),
                 user_limit=self.user_limit)

        node = VoiceChannelNode(channel=channel, previous=self.__tail)
        self.__tail.next = node
        self.channel_nodes.append(node)
        self.channels.append(node.channel)
        self.__tail = node
        await node.channel.move(after=node.previous.channel)
    
    async def delete_channel(self, channel: VoiceChannel):
        channel_node = None
        for node in self.channel_nodes:
            if node.channel == channel:
                channel_node = node
                if node == self.__head:
                    self.__head, self.__head.previous = self.__head.next, None
                    node.next = None

                elif node == self.__tail:
                    self.__tail, self.__tail.next = self.__tail.previous, None
                    node.previous = None

                else:
                    node.previous.next, node.next.previous, node.previous, node.next = node.next, node.previous, None, None
            
        self.channel_nodes.remove(channel_node)
        self.channels.remove(channel)
        await channel.delete()
    
    async def reorder(self):
        counter = 1
        for node in self:
            await node.channel.edit(name=f'{self.name_template} {counter}')
            counter += 1
        '''
        for node in self:
            if node not in self.channel_nodes:
                node.previous.next, node.next.previous = node.next, node.previous
                node.previous, node.next = None, None
        '''


class VoiceChannelNode:
    @property
    def channel(self):
        return self.__channel
    
    @property
    def next(self):
        return self.__next
    
    @next.setter
    def next(self, node):
        if node and type(node) != type(self):
            raise TypeError("Input of type VoiceChannelNode is mandatory.")
        
        self.__next = node

    @property
    def previous(self):
        return self.__previous
    
    @previous.setter
    def previous(self, node):
        if node and type(node) != type(self):
            raise TypeError("Input of type VoiceChannelNode is mandatory.")
        self.__previous = node
    
    def __init__(self, channel: VoiceChannel, previous: VoiceChannel | None=None, next: VoiceChannel | None=None):
        self.__channel = channel
        self.next = next if next else None
        self.previous = previous if previous else None

