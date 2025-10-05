// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract CarbonCredit {
    struct Credit {
        uint256 id;
        address owner;
        uint256 amount;
        bool retired;
    }

    mapping(uint256 => Credit) public credits;
    uint256 public nextId;

    event CreditIssued(uint256 id, address owner, uint256 amount);
    event CreditTransferred(uint256 id, address from, address to);
    event CreditRetired(uint256 id, address owner);

    function issueCredit(address to, uint256 amount) public {
    nextId++;
    credits[nextId] = Credit(nextId, to, amount, false);
    emit CreditIssued(nextId, to, amount);
    }


    function transferCredit(uint256 id, address to) public {
        require(credits[id].owner == msg.sender, "Not owner");
        require(!credits[id].retired, "Already retired");
        credits[id].owner = to;
        emit CreditTransferred(id, msg.sender, to);
    }

    function retireCredit(uint256 id) public {
        require(credits[id].owner == msg.sender, "Not owner");
        credits[id].retired = true;
        emit CreditRetired(id, msg.sender);
    }
}
